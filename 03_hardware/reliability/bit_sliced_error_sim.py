#!/usr/bin/env python3
"""Deterministic CH-05 reliability simulator: bit-sliced precision & error control.

Standard-library Python simulator comparing three optical MAC readout regimes:
  1. direct_analog: un-sliced full-range analog dot product.
  2. bit_sliced_open_loop: integer-rounded bit-sliced partial products without
     pilot drift tracking.
  3. bit_sliced_pilot_controlled: integer-rounded bit-sliced partial products
     paired with spatial-wavelength pilot drift cancellation and digital
     shift-and-add recombination.

Also models a WDM parity lane and N+1 fault-isolation state machine across
HEALTHY -> DRIFT_TRIM -> DEGRADED_RECAL -> ISOLATED_FAILOVER.

Grounded conceptually in:
  - Zhou et al., PhotoniX Synergy (2026), DOI 10.1007/s44519-026-00008-4
  - Zhu et al., Advanced Science (2026), DOI 10.1002/advs.202515689
All numeric parameters below are labeled simulation assumptions or design goals.

Usage:
  python3 03_hardware/reliability/bit_sliced_error_sim.py --dry-run
  python3 03_hardware/reliability/bit_sliced_error_sim.py --self-test
  python3 03_hardware/reliability/bit_sliced_error_sim.py --sweep --out build/reliability
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

# Textbook thermo-optic dn/dT values near 1550 nm (K^-1) for Si and Si3N4;
# athermal_goal reflects the CH-06 compensating-cladding design target.
MATERIAL_DNDT_PER_K: dict[str, float] = {
    "Si": 1.86e-4,
    "Si3N4": 2.45e-5,
    "athermal_goal": 2.0e-6,
}

SWEEP_DELTA_T_K: tuple[float, ...] = (0.0, 0.5, 1.0, 2.0, 5.0, 10.0)


@dataclass(frozen=True)
class ReliabilitySimConfig:
    bit_width: int = 12
    slice_bits: int = 1
    tile_len: int = 8
    num_trials: int = 256
    wavelength_nm: float = 1550.0
    mzi_eff_length_um: float = 200.0
    material: str = "Si3N4"
    delta_t_k: float = 2.0
    snr_db: float = 40.0  # electrical current SNR (20 dB optical SNR) for >=5-sigma slice margin
    crosstalk_db: float = -26.0  # optical power crosstalk ratio (-26 dB = 0.25% power)
    fab_sigma: float = 0.004
    slice_adc_bits: int = 6
    direct_adc_bits: int = 8
    pilot_suppression: float = 0.92
    wdm_channels: int = 4
    parity_threshold_lsb: float = 0.85
    seed: int = 20261227

    def validate(self) -> list[str]:
        errs: list[str] = []
        if self.bit_width not in (12, 16):
            errs.append(f"bit_width must be 12 or 16, got {self.bit_width}")
        if self.slice_bits not in (1, 2, 4):
            errs.append(f"slice_bits must be 1, 2, or 4, got {self.slice_bits}")
        if not (1 <= self.tile_len <= 32):
            errs.append(f"tile_len must be 1..32, got {self.tile_len}")
        if self.num_trials < 16:
            errs.append(f"num_trials must be >= 16, got {self.num_trials}")
        if not (1260.0 <= self.wavelength_nm <= 1625.0):
            errs.append(f"wavelength_nm must be in telecom bands (1260..1625), got {self.wavelength_nm}")
        if self.mzi_eff_length_um <= 0.0:
            errs.append("mzi_eff_length_um must be > 0")
        if self.material not in MATERIAL_DNDT_PER_K:
            errs.append(f"unknown material '{self.material}', expected one of {sorted(MATERIAL_DNDT_PER_K)}")
        if self.delta_t_k < 0.0:
            errs.append("delta_t_k must be >= 0")
        if not (0.0 <= self.pilot_suppression <= 1.0):
            errs.append("pilot_suppression must be in [0.0, 1.0]")
        if self.slice_adc_bits < 3 or self.direct_adc_bits < 4:
            errs.append("ADC bit depths too low (need slice >= 3, direct >= 4)")
        if self.wdm_channels < 2:
            errs.append("wdm_channels must be >= 2 for parity checking")
        if self.parity_threshold_lsb <= 0.0:
            errs.append("parity_threshold_lsb must be > 0")
        return errs


def thermo_optic_phase_rad(cfg: ReliabilitySimConfig, delta_t_k: float | None = None) -> float:
    dt = cfg.delta_t_k if delta_t_k is None else delta_t_k
    dn_dt = MATERIAL_DNDT_PER_K[cfg.material]
    l_eff_m = cfg.mzi_eff_length_um * 1e-6
    wavelength_m = cfg.wavelength_nm * 1e-9
    return (2.0 * math.pi * l_eff_m / wavelength_m) * dn_dt * dt


def mzi_quadrature_gain(phase_shift_rad: float) -> float:
    """Normalized MZI intensity ratio relative to quadrature bias (pi/2)."""
    return max(0.0, min(2.0, 2.0 * (math.cos((math.pi / 2.0 + phase_shift_rad) / 2.0) ** 2)))


def _quantize(value: float, full_scale: float, bits: int) -> float:
    if full_scale <= 0.0:
        return 0.0
    levels = (1 << bits) - 1
    clamped = max(0.0, min(full_scale, value))
    return round((clamped / full_scale) * levels) * (full_scale / levels)


def _decompose_unsigned_slices(mag: int, mag_bits: int, slice_bits: int) -> list[int]:
    num_slices = math.ceil(mag_bits / slice_bits)
    mask = (1 << slice_bits) - 1
    return [(mag >> (s * slice_bits)) & mask for s in range(num_slices)]


def _recombine_bit_sliced(
    a_vec: list[int],
    b_vec: list[int],
    cfg: ReliabilitySimConfig,
    rng: random.Random,
    *,
    ideal: bool,
    pilot_controlled: bool,
    phase_shift: float,
    noise_sigma_ratio: float,
    crosstalk_ratio: float,
    fab_offsets: dict[tuple[int, int], float] | None = None,
) -> float:
    """Compute a dot product via unsigned base-2^b slices and differential readouts."""
    mag_bits = cfg.bit_width - 1
    max_digit = (1 << cfg.slice_bits) - 1
    max_partial = float(cfg.tile_len * max_digit * max_digit)

    eff_phase = phase_shift * (1.0 - cfg.pilot_suppression) if pilot_controlled else phase_shift
    gain = 1.0 if ideal else mzi_quadrature_gain(eff_phase)

    a_slices = [_decompose_unsigned_slices(abs(v), mag_bits, cfg.slice_bits) for v in a_vec]
    b_slices = [_decompose_unsigned_slices(abs(v), mag_bits, cfg.slice_bits) for v in b_vec]
    a_signs = [1 if v >= 0 else -1 for v in a_vec]
    b_signs = [1 if v >= 0 else -1 for v in b_vec]

    num_slices = math.ceil(mag_bits / cfg.slice_bits)
    total = 0.0

    for sa in range(num_slices):
        for sb in range(num_slices):
            p_pos = 0
            p_neg = 0
            for k in range(len(a_vec)):
                prod = a_slices[k][sa] * b_slices[k][sb]
                if a_signs[k] * b_signs[k] >= 0:
                    p_pos += prod
                else:
                    p_neg += prod

            if ideal:
                hat_pos = float(p_pos)
                hat_neg = float(p_neg)
            else:
                fab_err = fab_offsets[(sa, sb)] if fab_offsets is not None else 0.0
                if pilot_controlled:
                    # Common-mode fab drift within the tile is partially tracked by pilot lane.
                    fab_err *= 1.0 - 0.5 * cfg.pilot_suppression
                # Adjacent-channel WDM crosstalk scales against full-scale tile energy.
                xt_pos = rng.gauss(0.0, crosstalk_ratio * max_partial)
                xt_neg = rng.gauss(0.0, crosstalk_ratio * max_partial)
                noise_pos = rng.gauss(0.0, noise_sigma_ratio * max_partial)
                noise_neg = rng.gauss(0.0, noise_sigma_ratio * max_partial)

                eff_gain = gain * (1.0 + fab_err)
                raw_pos = p_pos * eff_gain + xt_pos + noise_pos
                raw_neg = p_neg * eff_gain + xt_neg + noise_neg

                q_pos = _quantize(raw_pos, max_partial, cfg.slice_adc_bits)
                q_neg = _quantize(raw_neg, max_partial, cfg.slice_adc_bits)
                hat_pos = float(max(0, min(int(max_partial), round(q_pos))))
                hat_neg = float(max(0, min(int(max_partial), round(q_neg))))

            weight = float(1 << (cfg.slice_bits * (sa + sb)))
            total += weight * (hat_pos - hat_neg)

    return total


def _direct_analog_dot(
    a_vec: list[int],
    b_vec: list[int],
    cfg: ReliabilitySimConfig,
    rng: random.Random,
    phase_shift: float,
    noise_sigma_ratio: float,
    crosstalk_ratio: float,
    fab_err: float = 0.0,
) -> float:
    mag_max = float((1 << (cfg.bit_width - 1)) - 1)
    full_scale = cfg.tile_len * mag_max * mag_max
    exact = float(sum(x * y for x, y in zip(a_vec, b_vec)))
    gain = mzi_quadrature_gain(phase_shift)
    xt = rng.gauss(0.0, crosstalk_ratio * full_scale)
    noise = rng.gauss(0.0, noise_sigma_ratio * full_scale)
    raw = exact * gain * (1.0 + fab_err) + xt + noise
    # Shift signed range [-FS, +FS] into [0, 2*FS] for ADC quantization.
    q_shifted = _quantize(raw + full_scale, 2.0 * full_scale, cfg.direct_adc_bits)
    return q_shifted - full_scale


def _metrics(refs: list[float], preds: list[float], bit_width: int) -> dict[str, float]:
    n = len(refs)
    sq_err = sum((p - r) ** 2 for r, p in zip(refs, preds))
    sq_ref = sum(r * r for r in refs)
    rmse = math.sqrt(sq_err / n)
    rms_ref = math.sqrt(sq_ref / n) if sq_ref > 0 else 1.0
    rel_rmse = rmse / rms_ref
    exact_matches = sum(1 for r, p in zip(refs, preds) if abs(p - r) == 0.0)
    exact_rate = exact_matches / n
    if rmse == 0.0:
        sinad_db = 6.02 * bit_width + 1.76
        enob = float(bit_width)
    else:
        sinad_db = 20.0 * math.log10(rms_ref / rmse)
        enob = max(0.0, min(float(bit_width), (sinad_db - 1.76) / 6.02))
    return {
        "rmse": round(rmse, 4),
        "relative_rmse": round(rel_rmse, 6),
        "sinad_db": round(sinad_db, 2),
        "enob": round(enob, 2),
        "exact_match_rate": round(exact_rate, 4),
    }


def run_comparison(cfg: ReliabilitySimConfig) -> dict[str, object]:
    rng = random.Random(cfg.seed)
    mag_max = (1 << (cfg.bit_width - 1)) - 1
    phase_shift = thermo_optic_phase_rad(cfg)
    noise_sigma_ratio = 10.0 ** (-cfg.snr_db / 20.0)
    # Optical WDM crosstalk is a power ratio at the photodetector (10^(dB/10)).
    crosstalk_ratio = 10.0 ** (cfg.crosstalk_db / 10.0)

    # Sample a static fabrication profile once per simulated device and reuse across
    # all input trials and both open-loop and pilot-controlled paths.
    num_slices = math.ceil((cfg.bit_width - 1) / cfg.slice_bits)
    fab_offsets = {
        (sa, sb): (rng.gauss(0.0, cfg.fab_sigma) if cfg.fab_sigma > 0.0 else 0.0)
        for sa in range(num_slices)
        for sb in range(num_slices)
    }
    direct_fab_err = rng.gauss(0.0, cfg.fab_sigma) if cfg.fab_sigma > 0.0 else 0.0

    refs: list[float] = []
    direct_preds: list[float] = []
    open_loop_preds: list[float] = []
    pilot_preds: list[float] = []

    for _ in range(cfg.num_trials):
        a_vec = [rng.randint(-mag_max, mag_max) for _ in range(cfg.tile_len)]
        b_vec = [rng.randint(-mag_max, mag_max) for _ in range(cfg.tile_len)]
        refs.append(float(sum(x * y for x, y in zip(a_vec, b_vec))))

        direct_preds.append(
            _direct_analog_dot(
                a_vec,
                b_vec,
                cfg,
                rng,
                phase_shift,
                noise_sigma_ratio,
                crosstalk_ratio,
                fab_err=direct_fab_err,
            )
        )
        open_loop_preds.append(
            _recombine_bit_sliced(
                a_vec,
                b_vec,
                cfg,
                rng,
                ideal=False,
                pilot_controlled=False,
                phase_shift=phase_shift,
                noise_sigma_ratio=noise_sigma_ratio,
                crosstalk_ratio=crosstalk_ratio,
                fab_offsets=fab_offsets,
            )
        )
        pilot_preds.append(
            _recombine_bit_sliced(
                a_vec,
                b_vec,
                cfg,
                rng,
                ideal=False,
                pilot_controlled=True,
                phase_shift=phase_shift,
                noise_sigma_ratio=noise_sigma_ratio,
                crosstalk_ratio=crosstalk_ratio,
                fab_offsets=fab_offsets,
            )
        )

    return {
        "material": cfg.material,
        "delta_t_k": cfg.delta_t_k,
        "phase_shift_rad": round(phase_shift, 5),
        "open_loop_gain_drift_pct": round((mzi_quadrature_gain(phase_shift) - 1.0) * 100.0, 3),
        "pilot_residual_drift_pct": round(
            (mzi_quadrature_gain(phase_shift * (1.0 - cfg.pilot_suppression)) - 1.0) * 100.0, 3
        ),
        "direct_analog": _metrics(refs, direct_preds, cfg.bit_width),
        "bit_sliced_open_loop": _metrics(refs, open_loop_preds, cfg.bit_width),
        "bit_sliced_pilot_controlled": _metrics(refs, pilot_preds, cfg.bit_width),
    }


def simulate_parity_failover(cfg: ReliabilitySimConfig) -> dict[str, object]:
    """Simulate spatial-wavelength parity check (after ADC rounding) and N+1 failover FSM."""
    rng = random.Random(cfg.seed + 101)
    max_partial = cfg.tile_len * ((1 << cfg.slice_bits) - 1) ** 2
    parity_full_scale = float(cfg.wdm_channels * max_partial)
    parity_adc_bits = cfg.slice_adc_bits + math.ceil(math.log2(cfg.wdm_channels))
    noise_sigma = max_partial * (10.0 ** (-cfg.snr_db / 20.0))

    # 30 cycles: cycles 0..9 healthy, 10..11 mild drift, 12..19 hard ring unlock on lane 2.
    state = "HEALTHY"
    consecutive_faults = 0
    detected_fault_cycles = 0
    injected_fault_cycles = 0
    transitions: list[dict[str, object]] = []
    max_residual = 0.0

    for cycle in range(30):
        lanes = [rng.randint(0, max_partial) for _ in range(cfg.wdm_channels)]
        exact_sum = sum(lanes)
        noisy_lanes = [v + rng.gauss(0.0, noise_sigma) for v in lanes]
        noisy_parity = exact_sum + rng.gauss(0.0, noise_sigma)

        is_hard_fault = 12 <= cycle <= 19
        is_mild_drift = 10 <= cycle <= 11
        if is_mild_drift:
            sign = -1.0 if lanes[2] > max_partial / 2.0 else 1.0
            noisy_lanes[2] += sign * 1.2 * cfg.parity_threshold_lsb
        elif is_hard_fault:
            injected_fault_cycles += 1
            sign = -1.0 if lanes[2] > max_partial / 2.0 else 1.0
            noisy_lanes[2] += sign * 4.5 * cfg.parity_threshold_lsb

        # Quantize and round each lane and parity readout separately before comparison.
        rounded_lanes = [
            int(round(_quantize(v, float(max_partial), cfg.slice_adc_bits)))
            for v in noisy_lanes
        ]
        rounded_parity = int(round(_quantize(noisy_parity, parity_full_scale, parity_adc_bits)))
        residual = float(abs(rounded_parity - sum(rounded_lanes)))
        max_residual = max(max_residual, residual)
        flagged = residual > cfg.parity_threshold_lsb
        if is_hard_fault and flagged:
            detected_fault_cycles += 1

        prev_state = state
        if flagged:
            consecutive_faults += 1
            if consecutive_faults == 1:
                state = "DRIFT_TRIM"
            elif consecutive_faults == 2:
                state = "DEGRADED_RECAL"
            elif consecutive_faults >= 3:
                state = "ISOLATED_FAILOVER"
        else:
            if state != "ISOLATED_FAILOVER":
                consecutive_faults = 0
                state = "HEALTHY"

        if state != prev_state:
            transitions.append(
                {
                    "cycle": cycle,
                    "from": prev_state,
                    "to": state,
                    "residual_lsb": round(residual, 3),
                }
            )

    detection_rate = detected_fault_cycles / injected_fault_cycles if injected_fault_cycles else 0.0
    return {
        "wdm_channels": cfg.wdm_channels,
        "parity_threshold_lsb": cfg.parity_threshold_lsb,
        "injected_fault_cycles": injected_fault_cycles,
        "detected_fault_cycles": detected_fault_cycles,
        "detection_rate": round(detection_rate, 4),
        "max_residual_lsb": round(max_residual, 3),
        "final_state": state,
        "transitions": transitions,
    }


def run_sweep(base_cfg: ReliabilitySimConfig, out_dir: Path) -> dict[str, object]:
    out_dir.mkdir(parents=True, exist_ok=True)
    rows: list[dict[str, object]] = []
    for mat in ("Si", "Si3N4", "athermal_goal"):
        for dt in SWEEP_DELTA_T_K:
            cfg = ReliabilitySimConfig(
                **{**asdict(base_cfg), "material": mat, "delta_t_k": dt}
            )
            rows.append(run_comparison(cfg))

    failover = simulate_parity_failover(base_cfg)
    payload: dict[str, object] = {
        "config": asdict(base_cfg),
        "material_dndt_per_k": MATERIAL_DNDT_PER_K,
        "sweep": rows,
        "parity_failover": failover,
    }

    json_path = out_dir / "ch05_sweep_results.json"
    md_path = out_dir / "ch05_sweep_summary.md"
    json_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# CH-05 Bit-Sliced Error Control Sweep Summary",
        "",
        "Deterministic simulation output (seed `20261227`, simulation assumptions only).",
        "",
        "| Material | Delta T (K) | Open-Loop Drift (%) | Direct ENOB | Open-Loop ENOB | Pilot Bit-Sliced ENOB | Pilot Rel RMSE | Exact Match (%) |",
        "| --- | --- | --- | --- | --- | --- | --- | --- |",
    ]
    for r in rows:
        d = r["direct_analog"]
        o = r["bit_sliced_open_loop"]
        p = r["bit_sliced_pilot_controlled"]
        lines.append(
            f"| `{r['material']}` | {r['delta_t_k']:.1f} | {r['open_loop_gain_drift_pct']:+.2f}% "
            f"| {d['enob']:.2f} | {o['enob']:.2f} | {p['enob']:.2f} "
            f"| {p['relative_rmse']:.6f} | {p['exact_match_rate'] * 100.0:.1f}% |"
        )
    lines.extend(
        [
            "",
            f"Parity failover detection rate: `{failover['detection_rate'] * 100.0:.1f}%` "
            f"({failover['detected_fault_cycles']}/{failover['injected_fault_cycles']} injected fault cycles), "
            f"final state: `{failover['final_state']}`.",
        ]
    )
    md_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return {"json": str(json_path), "markdown": str(md_path), "rows": len(rows)}


def self_test() -> int:
    cfg = ReliabilitySimConfig()
    errs = cfg.validate()
    if errs:
        print(f"self-test: FAIL config validation: {errs}", file=sys.stderr)
        return 1

    # 1. Noiseless bit-sliced recombination must equal exact dot product with zero error.
    rng = random.Random(cfg.seed)
    mag_max = (1 << (cfg.bit_width - 1)) - 1
    for _ in range(64):
        a = [rng.randint(-mag_max, mag_max) for _ in range(cfg.tile_len)]
        b = [rng.randint(-mag_max, mag_max) for _ in range(cfg.tile_len)]
        exact = float(sum(x * y for x, y in zip(a, b)))
        got = _recombine_bit_sliced(
            a,
            b,
            cfg,
            rng,
            ideal=True,
            pilot_controlled=True,
            phase_shift=0.0,
            noise_sigma_ratio=0.0,
            crosstalk_ratio=0.0,
        )
        if got != exact:
            print(f"self-test: FAIL noiseless mismatch: got {got}, exact {exact}", file=sys.stderr)
            return 1

    # 2. Nominal comparison at Si3N4, Delta T = 2.0 K, 40 dB electrical SNR.
    res = run_comparison(cfg)
    direct = res["direct_analog"]
    open_loop = res["bit_sliced_open_loop"]
    pilot = res["bit_sliced_pilot_controlled"]

    if direct["enob"] >= 8.0:
        print(f"self-test: FAIL expected direct_analog ENOB < 8.0, got {direct['enob']}", file=sys.stderr)
        return 1
    if pilot["enob"] < 11.0 or pilot["relative_rmse"] >= 1e-3:
        print(f"self-test: FAIL expected pilot bit-sliced FP16-equiv recovery, got {pilot}", file=sys.stderr)
        return 1

    # 3. Pilot tracking must cut thermal-drift RMSE by >= 85% at Delta T = 5.0 K (Si3N4).
    high_dt_cfg = ReliabilitySimConfig(**{**asdict(cfg), "delta_t_k": 5.0})
    high_dt = run_comparison(high_dt_cfg)
    ol_rmse = high_dt["bit_sliced_open_loop"]["rmse"]
    p_rmse = high_dt["bit_sliced_pilot_controlled"]["rmse"]
    reduction = (ol_rmse - p_rmse) / ol_rmse if ol_rmse > 0 else 0.0
    if reduction < 0.85:
        print(
            f"self-test: FAIL expected >= 85% pilot RMSE reduction at 5 K, got {reduction:.3f} "
            f"(open_loop={ol_rmse}, pilot={p_rmse})",
            file=sys.stderr,
        )
        return 1

    # 4. Injected single-lane fault must achieve 100% detection and reach ISOLATED_FAILOVER.
    fo = simulate_parity_failover(cfg)
    if fo["detection_rate"] != 1.0 or fo["final_state"] != "ISOLATED_FAILOVER":
        print(f"self-test: FAIL parity failover unexpected result: {fo}", file=sys.stderr)
        return 1
    if not all(float(t["residual_lsb"]).is_integer() for t in fo["transitions"]):
        print(f"self-test: FAIL parity residuals must be rounded integers: {fo}", file=sys.stderr)
        return 1

    print(
        json.dumps(
            {
                "status": "PASS",
                "noiseless_exact": True,
                "nominal_direct_enob": direct["enob"],
                "nominal_open_loop_enob": open_loop["enob"],
                "nominal_pilot_enob": pilot["enob"],
                "nominal_pilot_rel_rmse": pilot["relative_rmse"],
                "dt5k_pilot_rmse_reduction_pct": round(reduction * 100.0, 2),
                "parity_detection_rate": fo["detection_rate"],
                "parity_final_state": fo["final_state"],
            },
            indent=2,
        )
    )
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="CH-05 bit-sliced precision & error control simulator.")
    parser.add_argument("--dry-run", action="store_true", help="Validate config without running full sweep.")
    parser.add_argument("--self-test", action="store_true", help="Run deterministic unit assertions.")
    parser.add_argument("--sweep", action="store_true", help="Run material x temperature sweep.")
    parser.add_argument("--out", type=Path, default=Path("build/reliability"), help="Output directory for sweep.")
    args = parser.parse_args()

    cfg = ReliabilitySimConfig()
    errs = cfg.validate()
    if errs:
        for e in errs:
            print(f"ERROR: {e}", file=sys.stderr)
        return 1

    if args.self_test:
        return self_test()

    if args.dry_run:
        print(json.dumps({"status": "ok", "mode": "dry-run", "config": asdict(cfg)}, indent=2))
        return 0

    if args.sweep:
        outputs = run_sweep(cfg, args.out)
        print(json.dumps({"status": "ok", "mode": "sweep", "outputs": outputs}, indent=2))
        return 0

    res = run_comparison(cfg)
    fo = simulate_parity_failover(cfg)
    print(json.dumps({"status": "ok", "mode": "compare", "comparison": res, "parity_failover": fo}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

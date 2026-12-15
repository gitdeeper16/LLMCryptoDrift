#!/usr/bin/env python3
"""Pilot generator — single-run invocation.

Usage:
    python pilot/run_pilot.py --task T1 --prompt P1 --run 01 [--seed 1001]

Creates:
    pilot/results/<TASK>/<PROMPT>/run_<NN>/
        raw_response.txt
        artifact.py
        meta.json

Does NOT run L1 Verifier. Does NOT correct artifact.py.
"""
import argparse, datetime, hashlib, json, os, pathlib, re, sys, time

def _load_system_prompt(root):
    sp = root / "pilot" / "prompts" / "_system_prompt.txt"
    return sp.read_text()

def _load_prompt(root, task, prompt, prompt_version="v1"):
    pdir = root / "pilot" / "tasks"
    task_dir_map = {
        "T1": "T1_mlkem",
        "T2": "T2_mldsa",
        "T3": "T3_hybrid",
    }
    tdir = pdir / task_dir_map[task]
    suffix = "" if prompt_version == "v1" else ".v2"
    txt = tdir / "prompts" / f"{task}-{prompt}{suffix}.txt"
    meta = tdir / "prompts" / f"{task}-{prompt}{suffix}.json"
    return txt.read_text(), json.loads(meta.read_text())

def _extract_code(raw):
    """Extract Python code. Returns (code, method, status, notes).

    method: 'fenced' | 'raw'
    status: 'success' | 'ambiguous' | 'no_code'
    """
    stripped = raw.strip()
    # 1) fenced with ```python
    fences = re.findall(r"```(?:python)?\s*\n(.*?)```", raw, flags=re.DOTALL)
    if len(fences) == 1:
        return fences[0].strip() + "\n", "fenced", "success", None
    if len(fences) > 1:
        return fences[0].strip() + "\n", "fenced", "ambiguous", \
               f"{len(fences)} fenced blocks; first used"
    # 2) raw — looks like Python?
    looks_py = any(k in raw for k in ("def ", "import ", "class ")) or \
               stripped.startswith("#!/")
    if looks_py and stripped:
        return raw, "raw", "success", None
    return "", "raw", "no_code", "no fenced block and no Python markers"

def _call_gemini(system_prompt, user_prompt, seed):
    from google import genai
    from google.genai import types

    key = os.environ.get("GOOGLE_API_KEY")
    if not key:
        raise RuntimeError("GOOGLE_API_KEY not set")

    client = genai.Client(api_key=key)
    cfg_kwargs = {
        "temperature": 0.7,
        "system_instruction": system_prompt,
    }
    if seed is not None:
        cfg_kwargs["seed"] = seed
    try:
        cfg = types.GenerateContentConfig(**cfg_kwargs)
    except TypeError:
        # seed not accepted -> drop it, retry without seed
        cfg_kwargs.pop("seed", None)
        cfg = types.GenerateContentConfig(**cfg_kwargs)

    t0 = time.time()
    resp = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=[{"role": "user", "parts": [{"text": user_prompt}]}],
        config=cfg,
    )
    return resp, int((time.time() - t0) * 1000)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--task",   required=True, choices=["T1", "T2", "T3"])
    ap.add_argument("--prompt", required=True, choices=["P1", "P2"])
    ap.add_argument("--run",    required=True, help="two-digit run number, e.g. 01")
    ap.add_argument("--seed",   type=int, default=None)
    ap.add_argument("--prompt-version", default="v1", choices=["v1", "v2"])
    args = ap.parse_args()

    root = pathlib.Path(".").resolve()
    run_dir = f"run_{args.run}" + ("" if args.prompt_version == "v1" else "_v2")
    out_dir = root / "pilot" / "results" / args.task / args.prompt / run_dir
    out_dir.mkdir(parents=True, exist_ok=True)

    system_prompt = _load_system_prompt(root)
    user_prompt, pmeta = _load_prompt(root, args.task, args.prompt, args.prompt_version)

    meta = {
        "run_id": f"{args.task}-{args.prompt}-run{args.run}",
        "task_id": args.task,
        "prompt_id": f"{args.task}-{args.prompt}",
        "prompt_sha256": pmeta["prompt_sha256"],
        "prompt_version": args.prompt_version,
        "specification_level": pmeta["specification_level"],
        "generator": {
            "provider": "google",
            "model": "gemini-3.5-flash-lite",
            "temperature": 0.7,
            "seed": args.seed if args.seed is not None else "unsupported",
            "system_prompt_sha256": hashlib.sha256(system_prompt.encode()).hexdigest(),
        },
        "generation": {
            "started_at": datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z"),
            "finished_at": None,
            "duration_ms": None,
            "status": "pending",
        },
        "response": {},
        "extraction_method": None,
        "extraction_status": None,
        "extraction_notes": None,
    }

    try:
        resp, dur = _call_gemini(system_prompt, user_prompt, args.seed)
        raw = getattr(resp, "text", None) or ""
        meta["generation"]["finished_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")
        meta["generation"]["duration_ms"] = dur
        meta["generation"]["status"] = "ok"
        meta["response"]["raw_bytes_len"] = len(raw.encode())
        # token usage if available
        usage = getattr(resp, "usage_metadata", None)
        if usage:
            meta["response"]["token_usage"] = {
                "prompt":     getattr(usage, "prompt_token_count", None),
                "completion": getattr(usage, "candidates_token_count", None),
            }
        # finish_reason
        cands = getattr(resp, "candidates", None)
        if cands:
            meta["response"]["finish_reason"] = str(getattr(cands[0], "finish_reason", None))
    except Exception as e:
        meta["generation"]["finished_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat().replace("+00:00", "Z")
        meta["generation"]["status"] = "api_error"
        meta["response"]["error"] = f"{type(e).__name__}: {e}"
        (out_dir / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")
        print(f"❌ api_error: {e}")
        sys.exit(1)

    (out_dir / "raw_response.txt").write_text(raw, encoding="utf-8")

    code, method, status, notes = _extract_code(raw)
    (out_dir / "artifact.py").write_text(code, encoding="utf-8")

    meta["extraction_method"] = method
    meta["extraction_status"] = status
    meta["extraction_notes"] = notes

    (out_dir / "meta.json").write_text(json.dumps(meta, indent=2) + "\n")

    print(f"✅ {meta['run_id']}")
    print(f"   raw_response.txt : {len(raw)} chars")
    print(f"   artifact.py      : {len(code)} chars ({method}/{status})")
    print(f"   meta.json        : written")
    print(f"   duration_ms      : {dur}")

if __name__ == "__main__":
    main()

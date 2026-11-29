#!/usr/bin/env python3
"""Convert the NG-DEMO-165 STEP assembly to USD and open it in Nomoyra Kit.

This script must run INSIDE Kit's embedded Python via --exec. Do not run it
with the Nomoyra project .venv because omni.* modules are provided by Kit.
"""
from __future__ import annotations

import asyncio
import os
import traceback
from pathlib import Path

import carb
import omni.converter.hoops
import omni.usd
from omni.kit.converter.hoops_core import HoopsOptions, get_instance, is_format_supported


def _log(message: str) -> None:
    carb.log_info(f"[NG-DEMO-165-KIT-IMPORT] {message}")


async def _convert_and_open() -> None:
    input_value = os.environ.get("NG165_STEP_INPUT")
    output_value = os.environ.get("NG165_USD_OUTPUT")
    if not input_value or not output_value:
        raise RuntimeError("NG165_STEP_INPUT and NG165_USD_OUTPUT environment variables are required")

    input_path = Path(input_value).resolve()
    output_path = Path(output_value).resolve()
    if not input_path.is_file():
        raise FileNotFoundError(f"STEP assembly does not exist: {input_path}")
    if output_path.exists():
        raise FileExistsError(f"Refusing to overwrite USD output: {output_path}")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    converter = get_instance()
    if converter is None:
        raise RuntimeError("omni.kit.converter.hoops_core did not initialize")
    if not is_format_supported(str(input_path)):
        raise RuntimeError(f"HOOPS CAD Converter does not report STEP support for: {input_path}")

    options = HoopsOptions()
    options.tessLOD = 2
    options.useMaterials = True
    options.convertMetadata = True
    options.convertCurves = False
    options.upAxis = omni.converter.hoops.UpAxis.eYup

    _log(f"Converting STEP: {input_path}")
    _log(f"USD output: {output_path}")
    output_url, status = await converter.create_converter_task(
        str(input_path), str(output_path), options.toArgs()
    )

    if status.error_code != 0 or not output_url:
        raise RuntimeError(
            f"HOOPS conversion failed: code={status.error_code}, message={status.error_msg}"
        )
    if not output_path.is_file():
        raise RuntimeError(
            f"Converter reported success but the expected output file is missing: {output_path}"
        )

    _log(f"Conversion completed: {output_url}")
    opened, error = await omni.usd.get_context().open_stage_async(str(output_path))
    if not opened:
        raise RuntimeError(f"USD conversion finished but Kit could not open the stage: {error}")

    stage = omni.usd.get_context().get_stage()
    root_layer = stage.GetRootLayer() if stage else None
    _log(f"Stage opened successfully: {root_layer.identifier if root_layer else output_path}")
    _log("NEXT: inspect viewport and Stage panel. Do not save over v001/v002/v003.")


def _finished(task: asyncio.Task) -> None:
    try:
        task.result()
    except Exception:
        carb.log_error("[NG-DEMO-165-KIT-IMPORT] FAILED:\n" + traceback.format_exc())


_task = asyncio.ensure_future(_convert_and_open())
_task.add_done_callback(_finished)

"""LLMCryptoDrift — L1 Verifier v0.2 package."""

__version__ = "0.2.0"

from .ast_analyzer_v2 import analyze, analyze_file  # noqa: F401
from .l1_verifier_v2 import (  # noqa: F401
    parse_legacy_hybrid,
    build_declaration,
    verify,
)

__all__ = [
    "analyze",
    "analyze_file",
    "parse_legacy_hybrid",
    "build_declaration",
    "verify",
    "__version__",
]

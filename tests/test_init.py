"""The warning of ``import qespace_cef`` in 1.3.1: known bugs, and the move to qespace_cft."""

import importlib
import subprocess
import sys
import warnings

import qespace_cef

URL = "https://github.com/qespace/qespace_cef/blob/v1.3.1/BUGS.md"


def test_import_warns_once_with_future_warning_and_the_url():
    """Re-running the package's __init__ gives one FutureWarning naming BUGS.md and qespace_cft."""
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        importlib.reload(qespace_cef)
    ours = [w for w in caught if "known bugs" in str(w.message)]
    assert len(ours) == 1
    assert ours[0].category is FutureWarning
    assert URL in str(ours[0].message)
    assert "qespace_cft 2.0" in str(ours[0].message)


def test_warning_shown_by_default_and_once_per_process():
    """A fresh interpreter with the default warning filters prints it once, for two imports."""
    code = "import qespace_cef; import qespace_cef.observables; import qespace_cef"
    result = subprocess.run(
        [sys.executable, "-c", code], capture_output=True, text=True, check=True
    )
    assert result.stderr.count(URL) == 1
    assert "FutureWarning" in result.stderr

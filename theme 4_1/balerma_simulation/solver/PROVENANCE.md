# Native solver provenance

- Official source: https://pypi.org/project/wntr/1.3.2/#files
- Wheel: https://files.pythonhosted.org/packages/83/2d/ac33f8c59671e7606f53ef3ad7c1b8fdef3665c149d016685190fc958cca/wntr-1.3.2-cp311-cp311-win_amd64.whl (use the official release file listing if a direct link is unavailable)
- Actual downloaded wheel filename: `wntr-1.3.2-cp311-cp311-win_amd64.whl`
- Verified PyPI SHA-256: `f934e53a9a75e88a17520674d2f0ac297a4bca2c1803d726e917209dcbf9350d`
- Original archive member: `wntr/epanet/libepanet/windows-x64/epanet22.dll`
- Extracted DLL SHA-256: `87fd7456a0b3ada99938e3e581b487248d9312f87a0e00eef56575169159e01d`
- Native EN_getversion returned 20200 (EPANET 2.2).
- `WNTR_LICENSE.md` is the original license from the wheel and includes the EPANET MIT notice and authors reference.
- The WNTR Python package was not installed. The original wheel was retrieved using authorized browser download because the environment had PIP_NO_INDEX and no matching cached package. Only the verified native library is used via ctypes, so WNTR's Python dependencies are not needed.

If the bundled library is unavailable, download the official wheel at the release page, verify its published checksum, and extract the exact archive member using Python `zipfile`. For other platforms obtain a compatible native EPANET 2.2 library from https://github.com/OpenWaterAnalytics/EPANET/releases/tag/v2.2, and use `--epanet-lib`.


import citedoc


def test_package_exposes_version() -> None:
    assert citedoc.__version__

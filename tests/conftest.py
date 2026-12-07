#!/usr/bin/python3
# Copyright 2023 Northern.tech AS
#
#    Licensed under the Apache License, Version 2.0 (the "License");
#    you may not use this file except in compliance with the License.
#    You may obtain a copy of the License at
#
#        http://www.apache.org/licenses/LICENSE-2.0
#
#    Unless required by applicable law or agreed to in writing, software
#    distributed under the License is distributed on an "AS IS" BASIS,
#    WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
#    See the License for the specific language governing permissions and
#    limitations under the License.

import packaging.version

import os
import pytest

from mender_test_containers.container_props import *
from mender_test_containers.conftest import *

TEST_CONTAINER_LIST = [MenderTestNoContainer]


@pytest.fixture(scope="session", params=TEST_CONTAINER_LIST)
def setup_test_container_props(request):
    return request.param


def get_distro_family():
    # Inherit this from the CI calling the tests
    distro_family = os.getenv("OS_FAMILY", "")
    assert distro_family != ""
    return distro_family


def get_distro_version():
    # Inherit this from the CI calling the tests
    distro_version = os.getenv("OS_VERSION_NAME", "")
    assert distro_version != ""
    return distro_version


def pytest_addoption(parser):
    parser.addoption("--mender-client-version", required=False)
    parser.addoption("--mender-client-deb-version", required=False)
    parser.addoption("--mender-connect-version", required=False)
    parser.addoption("--mender-connect-deb-version", required=False)
    parser.addoption("--mender-configure-version", required=False)
    parser.addoption("--mender-configure-deb-version", required=False)
    parser.addoption("--mender-artifact-version", required=False)
    parser.addoption("--mender-artifact-deb-version", required=False)
    parser.addoption("--mender-cli-version", required=False)
    parser.addoption("--mender-cli-deb-version", required=False)
    parser.addoption("--mender-client-version-inventory-script-version", required=False)
    parser.addoption(
        "--mender-client-version-inventory-script-deb-version", required=False
    )
    parser.addoption("--mender-setup-version", required=False)
    parser.addoption("--mender-setup-deb-version", required=False)
    parser.addoption("--mender-snapshot-version", required=False)
    parser.addoption("--mender-snapshot-deb-version", required=False)
    parser.addoption("--mender-flash-version", required=False)
    parser.addoption("--mender-flash-deb-version", required=False)
    parser.addoption("--mender-gateway-version", required=False)
    parser.addoption("--mender-gateway-deb-version", required=False)
    parser.addoption("--mender-monitor-version", required=False)
    parser.addoption("--mender-monitor-deb-version", required=False)
    parser.addoption("--mender-orchestrator-version", required=False)
    parser.addoption("--mender-orchestrator-deb-version", required=False)
    parser.addoption("--mender-orchestrator-support-version", required=False)
    parser.addoption("--mender-orchestrator-support-deb-version", required=False)
    parser.addoption("--mender-container-modules-version", required=False)
    parser.addoption("--mender-container-modules-deb-version", required=False)
    parser.addoption("--mender-binary-delta-version", required=False)
    parser.addoption("--mender-binary-delta-deb-version", required=False)
    parser.addoption("--mender-delta-container-modules-version", required=False)
    parser.addoption("--mender-delta-container-modules-deb-version", required=False)
    parser.addoption(
        "--commercial-tests", action="store_true", required=False, default=False
    )


@pytest.fixture(scope="session")
def mender_version(request):
    return request.config.getoption("--mender-client-version")


@pytest.fixture(scope="session")
def mender_client_package_name(mender_version):
    if mender_version.startswith("3."):
        return "mender-client"
    return "mender-client4"


@pytest.fixture(scope="session")
def mender_connect_version(request):
    return request.config.getoption("--mender-connect-version")


@pytest.fixture(scope="session")
def mender_configure_version(request):
    return request.config.getoption("--mender-configure-version")


@pytest.fixture(scope="session")
def mender_setup_version(request):
    return request.config.getoption("--mender-setup-version")


@pytest.fixture(scope="session")
def mender_snapshot_version(request):
    return request.config.getoption("--mender-snapshot-version")


@pytest.fixture(scope="session")
def mender_flash_version(request):
    return request.config.getoption("--mender-flash-version")


@pytest.fixture(scope="session")
def mender_gateway_version(request):
    return request.config.getoption("--mender-gateway-version")


@pytest.fixture(scope="session")
def mender_monitor_version(request):
    return request.config.getoption("--mender-monitor-version")


@pytest.fixture(scope="session")
def mender_client_version_inventory_script_version(request):
    return request.config.getoption("--mender-client-version-inventory-script-version")


def did_not_boot(err, *args):
    return issubclass(err[0], TestContainerDidNotboot)


def pytest_collection_modifyitems(config, items):
    if not config.getoption("--commercial-tests"):
        skip_commercial = pytest.mark.skip(
            reason="run with the commercial-tests option"
        )
        for item in items:
            if "commercial" in item.keywords:
                item.add_marker(skip_commercial)

    # Skip tests whose required CLI option (e.g. --mender-flash-deb-version)
    # was not provided. Tests advertise their requirements via the
    # `requires_option` marker, allowing per-package builds to skip
    # corresponding tests automatically.
    for item in items:
        for marker in item.iter_markers(name="requires_option"):
            opt = marker.args[0]
            if not config.getoption(opt):
                item.add_marker(
                    pytest.mark.skip(reason=f"{opt} not provided (package not built)")
                )
                break

    flaky_marker = pytest.mark.flaky(max_runs=3, rerun_filter=did_not_boot)
    for item in items:
        item.add_marker(flaky_marker)


@pytest.fixture(scope="session")
def mender_dist_packages_versions(request):
    """Returns dict matching package names and current versions"""

    return {
        "mender-client": request.config.getoption("--mender-client-deb-version"),
        "mender-client4": request.config.getoption("--mender-client-deb-version"),
        "mender-connect": request.config.getoption("--mender-connect-deb-version"),
        "mender-configure": request.config.getoption("--mender-configure-deb-version"),
        "mender-artifact": request.config.getoption("--mender-artifact-deb-version"),
        "mender-cli": request.config.getoption("--mender-cli-deb-version"),
        "mender-client-version-inventory-script": request.config.getoption(
            "--mender-client-version-inventory-script-deb-version"
        ),
        "mender-setup": request.config.getoption("--mender-setup-deb-version"),
        "mender-snapshot": request.config.getoption("--mender-snapshot-deb-version"),
        "mender-flash": request.config.getoption("--mender-flash-deb-version"),
        "mender-gateway": request.config.getoption("--mender-gateway-deb-version"),
        "mender-monitor": request.config.getoption("--mender-monitor-deb-version"),
        "mender-orchestrator": request.config.getoption(
            "--mender-orchestrator-deb-version"
        ),
        "mender-orchestrator-support": request.config.getoption(
            "--mender-orchestrator-support-deb-version"
        ),
        "mender-container-modules": request.config.getoption(
            "--mender-container-modules-deb-version"
        ),
        "mender-binary-delta": request.config.getoption(
            "--mender-binary-delta-deb-version"
        ),
        "mender-delta-container-modules": request.config.getoption(
            "--mender-delta-container-modules-deb-version"
        ),
    }


# Required for mender_test_containers/conftest.py::setup_mender_configured,
# which is only used on addons packages tests.
@pytest.fixture(scope="session")
def mender_deb_version(request):
    return "5.0.5"


def min_version_impl(request, marker, min_version):
    if min_version is None:
        # Package was not built/specified, no version constraint to enforce.
        return
    version_mark = request.node.get_closest_marker(marker)
    if version_mark is not None:
        try:
            if packaging.version.Version(
                version_mark.args[0]
            ) > packaging.version.Version(min_version):
                pytest.skip("Test requires %s %s" % (marker, version_mark.args[0]))
        except packaging.version.InvalidVersion:
            # Indicates that 'version' is likely a string (master).
            pass


@pytest.fixture(autouse=True)
def min_mender_client_version(request):
    min_version_impl(
        request,
        "min_mender_client_version",
        request.config.getoption("--mender-client-version"),
    )


@pytest.fixture(autouse=True)
def min_mender_connect_version(request):
    min_version_impl(
        request,
        "min_mender_connect_version",
        request.config.getoption("--mender-connect-version"),
    )


@pytest.fixture(autouse=True)
def min_mender_configure_version(request):
    min_version_impl(
        request,
        "min_mender_configure_version",
        request.config.getoption("--mender-configure-version"),
    )


@pytest.fixture(autouse=True)
def min_setup_version(request):
    min_version_impl(
        request,
        "min_setup_version",
        request.config.getoption("--mender-setup-version"),
    )


@pytest.fixture(autouse=True)
def min_snapshot_version(request):
    min_version_impl(
        request,
        "min_snapshot_version",
        request.config.getoption("--mender-snapshot-version"),
    )


@pytest.fixture(autouse=True)
def min_flash_version(request):
    min_version_impl(
        request,
        "min_flash_version",
        request.config.getoption("--mender-flash-version"),
    )


@pytest.fixture(autouse=True)
def min_mender_monitor_version(request):
    min_version_impl(
        request,
        "min_mender_monitor_version",
        request.config.getoption("--mender-monitor-version"),
    )


@pytest.fixture(autouse=True)
def min_mender_gateway_version(request):
    min_version_impl(
        request,
        "min_mender_gateway_version",
        request.config.getoption("--mender-gateway-version"),
    )

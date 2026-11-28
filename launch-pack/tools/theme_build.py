"""Build, check, and package the current Solidmint Shopify release."""

import argparse
import os
import subprocess
import sys
from time import time_ns

from production_inventory import verify_production_inventory
from release_evidence import STAMP, record_success, source_digest
from shopify_tools import shopify_command
from theme_refresh import PACK, TOOLS


def run(command, env):
    print('Running ' + ' '.join(command), flush=True)
    subprocess.run(command, cwd=TOOLS, env=env, check=True)


def build(*, verify_only=False, previews_only=False):
    if sys.flags.optimize:
        raise RuntimeError('Run without Python optimization so validation assertions stay enabled.')
    env = {**os.environ, 'CI': '1', 'SHOPIFY_CLI_NO_ANALYTICS': '1'}
    def python(*args):
        run([sys.executable, '-B', *args], env)

    runtime = PACK.parent / '.runtime'
    runtime.mkdir(exist_ok=True)
    lock = runtime / 'storefront-release.lock'
    try:
        with lock.open('x') as stream:
            stream.write(f'{os.getpid()}\n')
    except FileExistsError as error:
        raise RuntimeError(f'A release build is in progress, or a previous run was interrupted. Lock: {lock}') from error
    try:
        if previews_only:
            python('theme_refresh.py', '--previews-only')
            return

        shopify_command()
        if not verify_only:
            verify_production_inventory(PACK)
        (PACK / STAMP).unlink(missing_ok=True)
        python('physical_catalog.py')
        python('theme_refresh.py')
        expected_digest = source_digest(PACK)
        started_ns = time_ns()
        python('-m', 'unittest', 'discover', '-s', 'tests')
        python('theme_check.py')
        python('theme_validate.py')
        run(['node', '--test', 'tests/image-decode.test.cjs'], env)
        for check in ('check_marketplaces.cjs', 'check_shopify_purchase.cjs', 'check_footer_liquid.cjs', 'check_storefront_seo.cjs'):
            run(['node', check], env)
        for engine in ('chromium', 'webkit'):
            run(['node', 'check_native_responsive.cjs'], {**env, 'RESPONSIVE_ENGINE': engine})
        for engine in ('chromium', 'webkit', 'firefox'):
            run(['node', 'check_storefront_viewports.cjs', engine], env)
        record_success(PACK, expected_digest, started_ns)
        python('theme_release_record.py')
        if not verify_only:
            python('package_theme_collection.py')
            python('package_launch.py')
    finally:
        lock.unlink()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--verify-only', action='store_true', help='Regenerate and run every check without packaging either bundle')
    mode.add_argument('--previews-only', action='store_true', help='Regenerate preview HTML using previously built theme assets')
    build(**vars(parser.parse_args()))

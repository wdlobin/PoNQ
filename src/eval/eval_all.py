import argparse
import os
import subprocess
import sys

import yaml

if __name__ == '__main__':
    parser = argparse.ArgumentParser(
        description='compute all metrics')
    parser.add_argument('config', type=str, help='Path to config file.')
    parser.add_argument('-output_folder', type=str, default='out/', help='Path to test folder')
    parser.add_argument('-subd', type=int, default=0,
                        help='subdivision level.')
    args = parser.parse_args()
    with open(args.config, 'r') as f:
        cfg = yaml.load(f, Loader=yaml.Loader)
    name = cfg["training"]["model_name"][5:-3]

    suffix = ""
    if args.subd == 1:
        suffix = "_lite"
    elif args.subd > 1:
        suffix = "_lite_{}".format(args.subd)

    # Keep evaluation workers on the same package paths as the virtual environment.
    child_env = os.environ.copy()
    child_env.pop('PYTHONPATH', None)
    child_env.pop('PYTHONHOME', None)
    child_env['PYTHONNOUSERSITE'] = '1'

    jobs = [('ABC', 32), ('ABC', 64), ('Thingi', 32), ('Thingi', 64), ('Thingi', 128)]
    for dataset, resolution in jobs:
        script = f'src/eval/eval_{dataset.upper()}.py'
        predictions = f'{args.output_folder}/{dataset}_{name}_{resolution}{suffix}'
        result = subprocess.run([sys.executable, '-E', '-s', script, predictions], env=child_env)
        if result.returncode:
            sys.exit(result.returncode)

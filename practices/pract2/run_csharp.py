#!/usr/bin/env python3
"""Build with the newest locally installed .NET SDK, then run task 12."""
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

root = Path(__file__).resolve().parent
os.chdir(root)
if not shutil.which('dotnet'):
    sys.exit('Install a .NET SDK from https://dotnet.microsoft.com/download and retry.')
versions = subprocess.check_output(['dotnet', '--list-sdks'], text=True)
majors = [int(x) for x in re.findall(r'^(\d+)\.', versions, re.M) if int(x) >= 6]
if not majors:
    sys.exit('A .NET SDK version 6 or newer is required.')
framework = f'net{max(majors)}.0'
env = dict(os.environ, DOTNET_CLI_HOME=str(root/'build/dotnet-home'),
           DOTNET_CLI_TELEMETRY_OPTOUT='1', DOTNET_SKIP_FIRST_TIME_EXPERIENCE='1',
           DOTNET_GENERATE_ASPNET_CERTIFICATE='false')
subprocess.run(['dotnet', 'build', 'csharp/Practice.csproj',
                f'-p:PracticeFramework={framework}', '--ignore-failed-sources', '--nologo'],
               check=True, env=env)
subprocess.run(['dotnet', f'csharp/bin/Debug/{framework}/Practice.dll'], check=True, env=env)

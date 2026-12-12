"""Register the daily Windows task ShimmerIssueHealth (idempotent): 09:00 every day, hidden window, running
`pyw.exe -3.12 -X utf8 <main checkout>\\tools\\loop\\issue_health.py` with the main checkout as working directory
(the form of ShimmerPanelFreshness).

    py -3.12 -X utf8 tools/loop/register_issue_health_task.py            # create or replace the task
    py -3.12 -X utf8 tools/loop/register_issue_health_task.py --print    # print the task XML, change nothing

Running it twice leaves one task with the same definition (schtasks /Create /F replaces it). The main checkout is
found through tools/loop/shared_paths.py, so a run from any checkout names the main checkout's script.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import shared_paths  # noqa: E402

TASK = 'ShimmerIssueHealth'
START = '2026-12-13T09:00:00+03:00'


def task_xml(main):
    main = Path(main)
    script = main / 'tools' / 'loop' / 'issue_health.py'
    pyw = Path(os.environ.get('WINDIR', r'C:\WINDOWS')) / 'pyw.exe'
    return '''<?xml version="1.0" encoding="UTF-16"?>
<Task version="1.3" xmlns="http://schemas.microsoft.com/windows/2004/02/mit/task">
  <RegistrationInfo>
    <Description>Shimmer loop: every day at 09:00, GitHub issue health (stale issues, finished milestones, panel against issues, push age); ALERT.md when a threshold is crossed or the run is refused (tools/loop/issue_health.py).</Description>
    <URI>\\%s</URI>
  </RegistrationInfo>
  <Principals>
    <Principal id="Author">
      <LogonType>InteractiveToken</LogonType>
    </Principal>
  </Principals>
  <Settings>
    <DisallowStartIfOnBatteries>false</DisallowStartIfOnBatteries>
    <StopIfGoingOnBatteries>false</StopIfGoingOnBatteries>
    <Enabled>true</Enabled>
    <ExecutionTimeLimit>PT10M</ExecutionTimeLimit>
    <Hidden>true</Hidden>
    <MultipleInstancesPolicy>IgnoreNew</MultipleInstancesPolicy>
    <StartWhenAvailable>true</StartWhenAvailable>
    <UseUnifiedSchedulingEngine>true</UseUnifiedSchedulingEngine>
  </Settings>
  <Triggers>
    <CalendarTrigger>
      <StartBoundary>%s</StartBoundary>
      <ScheduleByDay>
        <DaysInterval>1</DaysInterval>
      </ScheduleByDay>
    </CalendarTrigger>
  </Triggers>
  <Actions Context="Author">
    <Exec>
      <Command>%s</Command>
      <Arguments>-3.12 -X utf8 "%s"</Arguments>
      <WorkingDirectory>%s</WorkingDirectory>
    </Exec>
  </Actions>
</Task>
''' % (TASK, START, escape(str(pyw)), escape(str(script)), escape(str(main)))


def register(main):
    xml = task_xml(main)
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / (TASK + '.xml')
        path.write_bytes(xml.encode('utf-16'))
        done = subprocess.run(['schtasks', '/Create', '/TN', TASK, '/XML', str(path), '/F'], capture_output=True,
                              text=True, stdin=subprocess.DEVNULL)
    print((done.stdout or done.stderr).strip())
    return done.returncode


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--print', action='store_true', dest='show', help='print the task XML and change nothing')
    args = ap.parse_args(argv)
    root = shared_paths.main_checkout(start=HERE)
    if args.show:
        print(task_xml(root))
        return 0
    return register(root)


if __name__ == '__main__':
    raise SystemExit(main())

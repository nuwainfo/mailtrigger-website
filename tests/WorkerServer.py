"""Run the built site the way Cloudflare Pages does."""

import os
import signal
import socket
import subprocess
import time

from tests import ROOT


class WorkerServer:
    STARTUP_SECONDS = 60

    @staticmethod
    def _findFreePort():
        with socket.socket() as probe:
            probe.bind(('127.0.0.1', 0))
            return probe.getsockname()[1]

    def __init__(self):
        self.port = self._findFreePort()
        self.url = f'http://localhost:{self.port}'
        self._process = None

    def _isAccepting(self):
        with socket.socket() as probe:
            return probe.connect_ex(('127.0.0.1', self.port)) == 0

    def start(self):
        command = ['npm', 'run', 'dev', '--', '--ip', '127.0.0.1', '--port', str(self.port), '--log-level', 'error']
        self._process = subprocess.Popen(command, cwd=ROOT, stdin=subprocess.DEVNULL, start_new_session=True,
                                         env={**os.environ, 'WRANGLER_SEND_METRICS': 'false'})

        deadline = time.monotonic() + self.STARTUP_SECONDS
        while time.monotonic() < deadline:
            if self._process.poll() is not None:
                raise RuntimeError(f'The site server exited with status {self._process.returncode}')
            if self._isAccepting():
                return

            time.sleep(0.2)

        self.stop()
        raise TimeoutError('The site server did not start in time')

    def stop(self):
        os.killpg(self._process.pid, signal.SIGTERM)
        self._process.wait(timeout=15)

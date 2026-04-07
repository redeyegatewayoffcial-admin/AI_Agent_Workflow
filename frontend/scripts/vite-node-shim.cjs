// Vite on Windows calls `child_process.exec("net use", ...)` to detect mapped drives.
// In some restricted environments, Node's child_process spawning is blocked (EPERM),
// which prevents Vite from even loading its config. This shim stubs out `net use`.

const { EventEmitter } = require('events');
const childProcess = require('child_process');

function makeDummyChild() {
  const cp = new EventEmitter();
  cp.stdout = new EventEmitter();
  cp.stderr = new EventEmitter();
  cp.kill = () => true;
  return cp;
}

const origExec = childProcess.exec.bind(childProcess);

childProcess.exec = function patchedExec(command, options, callback) {
  const cmd = String(command || '').trim();
  const cb = typeof options === 'function' ? options : callback;

  if (/^net\s+use\b/i.test(cmd)) {
    const dummy = makeDummyChild();
    // Async like real exec.
    process.nextTick(() => {
      if (typeof cb === 'function') cb(null, '', '');
    });
    return dummy;
  }

  return origExec(command, options, callback);
};


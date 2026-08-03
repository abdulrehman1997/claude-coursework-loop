#!/usr/bin/env node
/**
 * session-state — loud Stop hook.
 *
 * Contract (PLAN2 hooks table): refresh SESSION-STATE.md — FAIL LOUDLY
 * (non-zero + message), never silent-skip *when the convention applies*.
 *
 * Opt-in per project: applies only when SESSION-STATE.md exists at the
 * session's cwd (project root). No file → convention not adopted → exit 0.
 *
 * "Refreshed" = SESSION-STATE.md mtime is newer than the session's first
 * transcript event. Stale file at Stop → exit 2 with instructions, which
 * blocks the stop and makes Claude update the file, then stop again.
 * stop_hook_active guard prevents infinite loops (second pass exits 0
 * even if still stale, per Claude Code hook docs).
 */
const fs = require('fs');
const path = require('path');

const HOME = process.env.HOME || '';
const NEVER_NAG_DIRS = new Set([HOME, '/', '/tmp']);

function readStdin() {
  try {
    return fs.readFileSync(0, 'utf8');
  } catch {
    return '';
  }
}

function sessionStartMs(transcriptPath) {
  try {
    const fd = fs.openSync(transcriptPath, 'r');
    const buf = Buffer.alloc(64 * 1024);
    const n = fs.readSync(fd, buf, 0, buf.length, 0);
    fs.closeSync(fd);
    const firstLine = buf.toString('utf8', 0, n).split('\n')[0];
    const ts = JSON.parse(firstLine).timestamp;
    const ms = Date.parse(ts);
    return Number.isFinite(ms) ? ms : null;
  } catch {
    return null;
  }
}

function main() {
  let input = {};
  try {
    input = JSON.parse(readStdin() || '{}');
  } catch {
    process.exit(0); // malformed input: never wedge the session
  }

  if (input.stop_hook_active) process.exit(0); // loop guard

  const cwd = input.cwd || process.cwd();
  if (NEVER_NAG_DIRS.has(path.resolve(cwd))) process.exit(0);

  const stateFile = path.join(cwd, 'SESSION-STATE.md');
  let stat;
  try {
    stat = fs.statSync(stateFile);
  } catch {
    process.exit(0); // project has not adopted the convention
  }

  const startMs = sessionStartMs(input.transcript_path || '');
  if (startMs === null) {
    // Cannot establish session start — fail loud rather than silently skip,
    // but as a message, not a block (no way to verify freshness).
    console.error('[session-state] Could not read session start time; ' +
      'verify SESSION-STATE.md is current before closing.');
    process.exit(0);
  }

  if (stat.mtimeMs >= startMs) process.exit(0); // refreshed this session

  console.error(
    '[session-state] BLOCKED: this project keeps a SESSION-STATE.md and it ' +
    'was not refreshed this session. Update it now using the session-handoff ' +
    'skill format (What worked w/ evidence, What failed w/ why, Untried, ' +
    'File states, Decisions, Blockers, Exact next step), then stop again.'
  );
  process.exit(2);
}

main();

// Open the compiled knowledge base (an SQLite file) in memory with SQLite's own WebAssembly build.
import sqlite3InitModule from '@sqlite.org/sqlite-wasm';

export async function openKnowledge(bytes) {
  const sqlite3 = await sqlite3InitModule({ print: () => {}, printErr: () => {} });
  const data = new Uint8Array(bytes); // a plain Uint8Array (Node Buffers are rejected by the allocator)
  const p = sqlite3.wasm.allocFromTypedArray(data);
  const db = new sqlite3.oo1.DB();
  const { capi } = sqlite3;
  db.checkRc(capi.sqlite3_deserialize(db.pointer, 'main', p, data.length, data.length,
    capi.SQLITE_DESERIALIZE_FREEONCLOSE | capi.SQLITE_DESERIALIZE_READONLY));
  const rows = (sql, bind) => db.exec({ sql, bind, rowMode: 'object', returnValue: 'resultRows' });
  return { rows, one: (sql, bind) => rows(sql, bind)[0] ?? null, version: sqlite3.version.libVersion };
}

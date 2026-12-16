// Open the compiled knowledge base (an SQLite file) in memory with SQLite's own WebAssembly build.
import sqlite3InitModule from '@sqlite.org/sqlite-wasm';

export type Bind = (string | number | null)[];
export interface Knowledge {
  rows<T>(sql: string, bind?: Bind): T[];
  one<T>(sql: string, bind?: Bind): T | null;
  version: string;
}

export async function openKnowledge(bytes: ArrayBuffer | Uint8Array): Promise<Knowledge> {
  // The package's types take no options, but the module accepts Emscripten's print hooks; silence its startup log.
  const init = sqlite3InitModule as unknown as (o: { print(): void; printErr(): void }) => ReturnType<typeof sqlite3InitModule>;
  const sqlite3 = await init({ print: () => {}, printErr: () => {} });
  const data = new Uint8Array(bytes); // a plain Uint8Array (Node Buffers are rejected by the allocator)
  const p = sqlite3.wasm.allocFromTypedArray(data);
  const db = new sqlite3.oo1.DB();
  const { capi } = sqlite3;
  db.checkRc(capi.sqlite3_deserialize(db.pointer!, 'main', p, data.length, data.length,
    capi.SQLITE_DESERIALIZE_FREEONCLOSE | capi.SQLITE_DESERIALIZE_READONLY));
  const rows = <T>(sql: string, bind?: Bind): T[] =>
    db.exec({ sql, bind: bind as never, rowMode: 'object', returnValue: 'resultRows' }) as T[];
  return { rows, one: <T>(sql: string, bind?: Bind) => rows<T>(sql, bind)[0] ?? null, version: sqlite3.version.libVersion };
}

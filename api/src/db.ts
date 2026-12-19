import pg from "pg";
export const db = new pg.Pool({max:10,connectionTimeoutMillis:4000,idleTimeoutMillis:10000});
export type Client=pg.PoolClient;
export async function tx<T>(fn:(c:Client)=>Promise<T>):Promise<T>{
 const c=await db.connect();try{await c.query("BEGIN");const result=await fn(c);await c.query("COMMIT");return result;}catch(e){await c.query("ROLLBACK");throw e;}finally{c.release();}
}

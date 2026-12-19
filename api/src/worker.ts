import {db,tx} from "./db.js";
import {writeFileSync} from "node:fs";
import {randomUUID} from "node:crypto";
import {createClient} from "redis";
const redis=createClient({url:process.env.REDIS_URL||"redis://redis:6379",socket:{connectTimeout:3000,reconnectStrategy:false}});
redis.on("error",()=>console.log(JSON.stringify({component:"retention-worker",event:"redis_unavailable"})));
async function job(key:string,simulated=false,fail=false){
 try{
  const result=await tx(async c=>{
   await c.query("SELECT pg_advisory_xact_lock(hashtextextended($1,0))",[key]);
   const {rows:[old]}=await c.query("SELECT * FROM scheduled_jobs WHERE job_key=$1",[key]);
   if(old?.status==="completed")return {...old,replayed:true};
   if(fail)throw new Error("SIMULATED_FAILURE");
   let affected=0;
   if(!simulated){
    const v=await c.query("UPDATE knowledge_sources SET active=false,updated_at=now() WHERE active AND retention_until<=now()");
    affected=v.rowCount||0;
    await c.query("DELETE FROM knowledge_chunks c USING knowledge_sources s WHERE s.tenant_id=c.tenant_id AND s.id=c.source_id AND NOT s.active");
   }
   const {rows:[v]}=await c.query("INSERT INTO scheduled_jobs(job_key,kind,status,affected) VALUES($1,$2,'completed',$3) ON CONFLICT(job_key) DO UPDATE SET status='completed',attempts=scheduled_jobs.attempts+1,affected=excluded.affected,error_code=NULL,updated_at=now() RETURNING *",[key,simulated?"incident_probe":"policy_retention",affected]);return {...v,replayed:false};
  });console.log(JSON.stringify({component:"retention-worker",...result}));return result;
 }catch{
  const {rows:[v]}=await db.query("INSERT INTO scheduled_jobs(job_key,kind,status,error_code) VALUES($1,$2,'failed',$3) ON CONFLICT(job_key) DO UPDATE SET status='failed', attempts=scheduled_jobs.attempts+1,error_code=excluded.error_code,updated_at=now() WHERE scheduled_jobs.status!='completed' RETURNING *",[key,simulated?"incident_probe":"policy_retention",simulated?"SIMULATED_FAILURE":"JOB_FAILED"]);console.log(JSON.stringify({component:"retention-worker",...v}));return v;
 }
}
async function incident(){
 const key="incident:"+randomUUID();const failed=await job(key,true,true),recovered=await job(key,true),replay=await job(key,true);
 const pass=failed?.status==="failed"&&recovered?.status==="completed"&&recovered?.attempts===2&&replay?.replayed===true;
 console.log(JSON.stringify({incident:"scheduled_job",failed:failed?.status,recovered:recovered?.status,replayed:replay?.replayed,passed:pass}));await db.end();process.exitCode=pass?0:1;
}
async function main(){
 if(process.argv.includes("--incident"))return incident();
 let stopping=false;for(const sig of ["SIGTERM","SIGINT"] as const)process.on(sig,()=>{stopping=true;});
 try{await redis.connect()}catch{}
 while(!stopping){
  try{
   // Each minute is a distinct idempotent schedule; a failed minute is retried before the next schedule.
   const {rows}=await db.query("SELECT job_key FROM scheduled_jobs WHERE kind='policy_retention' AND status='failed' ORDER BY updated_at LIMIT 5");
   for(const row of rows)await job(row.job_key);
   await job("retention:"+new Date().toISOString().slice(0,16));
   if(redis.isReady)await redis.set("peoplecore:worker:heartbeat",new Date().toISOString(),{EX:180});
   writeFileSync("/tmp/peoplecore-worker-health",String(Date.now()));
  }catch{console.log(JSON.stringify({component:"retention-worker",event:"iteration_failed"}))}
  for(let i=0;i<60&&!stopping;i++)await new Promise(resolve=>setTimeout(resolve,1000));
 }
 if(redis.isOpen)await redis.quit();await db.end();
}
void main().catch(()=>{process.exitCode=1});

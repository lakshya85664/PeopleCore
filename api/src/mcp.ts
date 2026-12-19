import {Router} from "express";
import {rateLimit} from "express-rate-limit";
import {z} from "zod";
import {db} from "./db.js";
import {Actor} from "./policy.js";
const tools=[
 {name:"get_my_leave_balance",description:"Return own current-year leave balance",inputSchema:{type:"object",properties:{},additionalProperties:false}},
 {name:"get_my_attendance",description:"Return own latest seven attendance records",inputSchema:{type:"object",properties:{},additionalProperties:false}}
];
const envelope=z.object({jsonrpc:z.literal("2.0"),id:z.union([z.string(),z.number()]).optional(),method:z.string().max(100),params:z.unknown().optional()}).strict();
export function mcpRouter(){
 const router=Router();
 router.use(rateLimit({windowMs:60000,limit:60,keyGenerator:(_q,r)=>(r.locals.actor as Actor).id,standardHeaders:true,legacyHeaders:false}));
 router.post("/",async(q,r)=>{
  const v=envelope.safeParse(q.body);if(!v.success){r.status(400).json({jsonrpc:"2.0",id:null,error:{code:-32600,message:"Invalid request"}});return;}
  const {id,method,params}=v.data;const result=(data:unknown)=>r.json({jsonrpc:"2.0",id:id??null,result:data});const error=(code:number,message:string)=>r.json({jsonrpc:"2.0",id:id??null,error:{code,message}});
  if(method==="notifications/initialized"){r.status(202).end();return}
  if(id===undefined){r.status(400).json({jsonrpc:"2.0",id:null,error:{code:-32600,message:"ID required"}});return;}
  if(method==="initialize"){result({protocolVersion:"2025-03-26",capabilities:{tools:{listChanged:false}},serverInfo:{name:"peoplecore-readonly",version:"1.0.0"}});return}
  if(method==="ping"){result({});return}
  if(method==="tools/list"){result({tools});return}
  if(method==="tools/call"){
   const b=z.object({name:z.enum(["get_my_leave_balance","get_my_attendance"]),arguments:z.object({}).strict().default({})}).strict().safeParse(params);
   if(!b.success){error(-32602,"Invalid tool or arguments");return;}
   const a=r.locals.actor as Actor;
   const rows=b.data.name==="get_my_leave_balance"?(await db.query("SELECT year,remaining FROM leave_balances WHERE tenant_id=$1 AND employee_id=$2 AND year=extract(year from current_date)",[a.tenant_id,a.employee_id])).rows:(await db.query("SELECT work_date,check_in,check_out FROM attendance WHERE tenant_id=$1 AND employee_id=$2 ORDER BY work_date DESC LIMIT 7",[a.tenant_id,a.employee_id])).rows;
   result({content:[{type:"text",text:JSON.stringify(rows)}],isError:false});return;
  }
  error(-32601,"Method not found");
 });return router;
}

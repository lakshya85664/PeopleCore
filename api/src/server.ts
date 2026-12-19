import app from "./app.js";
import {db} from "./db.js";
const server=app.listen(4000,"0.0.0.0");
for(const signal of ["SIGTERM","SIGINT"] as const)process.on(signal,()=>server.close(()=>{void db.end().then(()=>process.exit(0));}));

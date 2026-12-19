import {describe,it,expect} from "vitest";
import request from "supertest";
import app from "../src/app.js";
describe("release security endpoints",()=>{
 it("MCP requires authentication",async()=>expect((await request(app).post("/api/v1/mcp").send({jsonrpc:"2.0",id:1,method:"tools/list"})).status).toBe(401));
 it("operations requires authentication",async()=>expect((await request(app).get("/api/v1/operations")).status).toBe(401));
 it("schedule requires authentication",async()=>expect((await request(app).get("/api/v1/shifts/schedule")).status).toBe(401));
 it("holiday administration requires authentication",async()=>expect((await request(app).post("/api/v1/holidays").send({day:"2027-01-01",name:"Test"})).status).toBe(401));
});

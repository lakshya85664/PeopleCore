import {describe,it,expect} from "vitest";
import request from "supertest";
import app from "../src/app.js";
import {Actor,subjectScope,periodDays,payroll,hr} from "../src/policy.js";
const a:Actor={id:"1",employee_id:"1",tenant_id:"t",role:"employee",sid:"s",name:"Test"};
describe("core security",()=>{
 it("health",async()=>{expect((await request(app).get("/health")).status).toBe(200)});
 it("rejects unauthenticated",async()=>{expect((await request(app).get("/api/v1/employees")).status).toBe(401)});
 it("rejects invalid JWT",async()=>{expect((await request(app).get("/api/v1/payslips").set("Authorization","Bearer invalid")).status).toBe(401)});
 it("validates login",async()=>{expect((await request(app).post("/api/v1/auth/login").send({email:"bad",password:"x"})).status).toBe(400)});
 it("employee scope is own record",()=>{expect(subjectScope(a).sql).toContain("e.id=$2");expect(subjectScope(a).params).toEqual(["t","1"])});
 it("manager scope includes reports",()=>expect(subjectScope({...a,role:"manager"}).sql).toContain("manager_id=$2"));
 it("HR doesn't access payroll",()=>expect(payroll({...a,role:"hr"})).toBe(false));
 it("payroll isn't HR",()=>expect(hr({...a,role:"payroll"})).toBe(false));
 it("leap year",()=>expect(periodDays("2024-02")).toBe(29));
 it("normal February",()=>expect(periodDays("2025-02")).toBe(28));
});

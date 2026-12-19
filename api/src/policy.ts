export type Role="employee"|"manager"|"hr"|"payroll"|"administrator";
export type Actor={id:string;tenant_id:string;employee_id:string;role:Role;sid:string;name:string};
export const hr=(a:Actor)=>["hr","administrator"].includes(a.role);
export const payroll=(a:Actor)=>["payroll","administrator"].includes(a.role);
export const staff=(a:Actor)=>hr(a)||payroll(a);
export function subjectScope(a:Actor, alias="e", allowPayroll=false){
 return hr(a)||(allowPayroll&&payroll(a))?{sql:alias+".tenant_id=$1",params:[a.tenant_id]}:
 {sql:`${alias}.tenant_id=$1 AND (${alias}.id=$2${a.role==="manager"?` OR ${alias}.manager_id=$2`:""})`,params:[a.tenant_id,a.employee_id]};
}
export function periodDays(period:string){
 const [y,m]=period.split("-").map(Number);return new Date(Date.UTC(y,m,0)).getUTCDate();
}

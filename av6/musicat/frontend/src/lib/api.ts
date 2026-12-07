import { cookies } from 'next/headers';
const base = process.env.API_URL || 'http://localhost:5000';
export async function api<T=any>(path:string, init:RequestInit={}) : Promise<T> {
 const token=cookies().get('musicat_token')?.value;
 const headers=new Headers(init.headers); if(init.body)headers.set('Content-Type','application/json'); if(token)headers.set('Authorization',`Bearer ${token}`);
 const res=await fetch(`${base}/api/${path.replace(/^\//,'')}`,{...init,headers,cache:'no-store'});
 if(!res.ok){const data=await res.json().catch(()=>({}));throw new Error(data.erro||`Erro ${res.status}`)}
 if(res.status===204)return undefined as T;return res.json();
}

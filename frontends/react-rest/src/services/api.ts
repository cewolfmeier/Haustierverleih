import axios from "axios";

export type Response<TRES> = {
  statusText: string;
  status: number;
  data: TRES | null;
  errors: {json: any} | null;
}

type Request<TREQ> = {
    data: TREQ | null;
}

type Credentials = {
    username:string;
    password:string;
}

export const api = axios.create({
    withCredentials: true,
    baseURL: import.meta.env.VITE_API_URL+"/api/v0",
    headers: {
        'Content-Type': 'application/json'
    },
    timeout: 1000,
});

export const actions = {
    getAll : async<TRES>(path:string): Promise<Response<TRES[]>> => {
        const {data} = await api.get(path, {headers:{Authorization: `Bearer ${JSON.parse(localStorage.getItem("accessToken")?? "")}`}});
        return data
    },
    getById : async<TRES>(path:string, id:string): Promise<Response<TRES>> => {
        return await api.get(path+"/"+id, {headers:{Authorization: `Bearer ${JSON.parse(localStorage.getItem("accessToken")?? "")}`}});
    },
    login : async<TRES>(credentials:Credentials): Promise<Response<TRES>> => {
        return await api.post("/login", {},
            {
                headers:{
                    Authorization:  'Basic ' + btoa(credentials.username + ":" + credentials.password)
                },
            });
    },
    logout : async<TRES>(): Promise<Response<TRES>> => {
        return await api.delete("/logout", {headers:{Authorization: `Bearer ${JSON.parse(localStorage.getItem("accessToken")?? "")}`}});
    },
};

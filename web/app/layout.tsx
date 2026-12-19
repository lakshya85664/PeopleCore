import "./styles.css";
import type {Metadata} from "next";
export const metadata:Metadata={title:"PeopleCore | Workforce Workspace",description:"Synthetic workforce management and HR operations"};
export default function Layout({children}:{children:React.ReactNode}){return <html lang="en"><body>{children}</body></html>}

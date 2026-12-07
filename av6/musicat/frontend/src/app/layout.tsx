import './globals.css';import { Navbar } from '@/components/Navbar';
export const metadata={title:'MusiCat — divulgação musical',description:'Descubra, publique e avalie música.'};
export default function RootLayout({children}:{children:React.ReactNode}){return <html lang="pt-BR"><body><Navbar/><main className="mx-auto max-w-6xl px-5 py-8">{children}</main></body></html>}

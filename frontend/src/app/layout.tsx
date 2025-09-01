import type { Metadata } from "next";
import { Inter } from "next/font/google";
import "./globals.css";
import { QueryProvider } from "@/components/providers/QueryProvider";
import { Toaster } from "react-hot-toast";

const inter = Inter({ subsets: ["latin"] });

export const metadata: Metadata = {
  title: "FileBuddy - AI File Management",
  description: "Automated file management system with AI-driven classification",
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang='en'>
      <body className={inter.className}>
        <QueryProvider>
          <div className='min-h-screen bg-gray-50'>
            <main>{children}</main>
          </div>
          <Toaster position='top-right' />
        </QueryProvider>
      </body>
    </html>
  );
}

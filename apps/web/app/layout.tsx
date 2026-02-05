import "./globals.css";

export const metadata = {
  title: "Secure Academic ERP",
  description: "Secure Academic ERP with Financial Ledger & Audit Trail"
};

export default function RootLayout({
  children
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className="min-h-screen">
        {children}
      </body>
    </html>
  );
}
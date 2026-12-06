import { LoginPage } from "@/modules/auth";

export default function Page({ searchParams }: PageProps<"/login">) {
  return <LoginPage searchParams={searchParams} />;
}

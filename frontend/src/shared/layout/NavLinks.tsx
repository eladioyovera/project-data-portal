"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";

export type NavItem = { id: string; title: string; href: string };

export function NavLinks({ items }: { items: readonly NavItem[] }) {
  const pathname = usePathname();
  return (
    <ul data-testid="module-nav">
      {items.map((item) => {
        const active = item.href === "/" ? pathname === "/" : pathname.startsWith(item.href);
        return (
          <li key={item.id}>
            <Link href={item.href} aria-current={active ? "page" : undefined}>
              {item.title}
            </Link>
          </li>
        );
      })}
    </ul>
  );
}

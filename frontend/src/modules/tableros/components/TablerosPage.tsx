import { Placeholder } from "@/shared/ui/Placeholder";

import { tablerosModule } from "../module";

export function TablerosPage() {
  return (
    <Placeholder
      title={tablerosModule.title}
      description={tablerosModule.description}
      phase="fase 5"
      requirements="RF-17 a RF-21"
    />
  );
}

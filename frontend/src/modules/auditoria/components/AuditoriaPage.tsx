import { Placeholder } from "@/shared/ui/Placeholder";

import { auditoriaModule } from "../module";

export function AuditoriaPage() {
  return (
    <Placeholder
      title={auditoriaModule.title}
      description={auditoriaModule.description}
      phase="fase 6"
      requirements="RF-22 y RF-23"
    />
  );
}

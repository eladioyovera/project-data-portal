import { Placeholder } from "@/shared/ui/Placeholder";

import { calidadModule } from "../module";

export function CalidadPage() {
  return (
    <Placeholder
      title={calidadModule.title}
      description={calidadModule.description}
      phase="fase 4"
      requirements="RF-09 a RF-12"
    />
  );
}

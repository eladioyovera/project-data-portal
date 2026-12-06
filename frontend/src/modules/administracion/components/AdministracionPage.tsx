import { Placeholder } from "@/shared/ui/Placeholder";

import { administracionModule } from "../module";

export function AdministracionPage() {
  return (
    <Placeholder
      title={administracionModule.title}
      description={administracionModule.description}
      phase="fase 6"
      requirements="RF-24 y RF-25"
    />
  );
}

import { Placeholder } from "@/shared/ui/Placeholder";

import { catalogoModule } from "../module";

export function CatalogoPage() {
  return (
    <Placeholder
      title={catalogoModule.title}
      description={catalogoModule.description}
      phase="fase 4"
      requirements="RF-13 a RF-16"
    />
  );
}

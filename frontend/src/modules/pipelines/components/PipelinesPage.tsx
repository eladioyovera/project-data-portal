import { Placeholder } from "@/shared/ui/Placeholder";

import { pipelinesModule } from "../module";

export function PipelinesPage() {
  return (
    <Placeholder
      title={pipelinesModule.title}
      description={pipelinesModule.description}
      phase="fase 2"
      requirements="RF-04 a RF-07"
    />
  );
}

import { getCurrentUser, hasAnyRole } from "@/shared/auth/current-user";

import { calidadModule } from "../module";
import { STEWARD_ROLES } from "../types";
import { QualityNav, type QualityTab } from "./QualityNav";

export async function QualityHeader({ current }: { current: QualityTab }) {
  const user = await getCurrentUser();
  return (
    <>
      <h1>{calidadModule.title}</h1>
      <p className="lead">{calidadModule.description}</p>
      <QualityNav current={current} showDuplicates={hasAnyRole(user, STEWARD_ROLES)} />
    </>
  );
}

import { ArkmapixSymbol } from "./ArkmapixSymbol";
import { PRODUCT_NAME } from "./brand";

/**
 * Lockup de submarca del manual ARKMAPIX (§02): símbolo, ARKMAPIX en versales con tracking
 * +0.09em, filete vertical en verdegrís y el descriptor del producto en peso 400.
 * El texto visible («ARKMAPIX Dark») es también su nombre accesible (WCAG 2.5.3).
 */
export function BrandLockup({ size = "regular" }: { size?: "regular" | "large" }) {
  return (
    <span
      className={`lockup${size === "large" ? " lockup--large" : ""}`}
      data-testid="brand-lockup"
    >
      <ArkmapixSymbol size={size === "large" ? 36 : 28} />
      <span className="lockup__name">ARKMAPIX</span>
      <span className="lockup__rule" aria-hidden="true" />
      <span className="lockup__product"> {PRODUCT_NAME}</span>
    </span>
  );
}

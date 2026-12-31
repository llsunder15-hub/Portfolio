package retailops;

import java.time.LocalDate;

/** Amounts are integer ten-thousandths of GBP: no binary floating-point ledger arithmetic. */
public record Transaction(String invoice, String sku, String description, int quantity,
                          LocalDate date, long unitPrice, String customer, String country) {
    public boolean sale() { return quantity > 0 && !invoice.toUpperCase(java.util.Locale.ROOT).startsWith("C"); }
    public long signedAmount() { return Math.multiplyExact(unitPrice, (long) quantity); }
    public boolean merchandise() { return !sku.isEmpty() && Character.isDigit(sku.charAt(0)); }
}

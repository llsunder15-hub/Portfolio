package retailops;

import java.io.*;
import java.math.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.*;
import java.time.format.*;
import java.util.*;
import java.util.zip.GZIPInputStream;

public final class RetailRepository {
    public record Audit(long raw, long accepted, long invalid, long nonPositivePrice,
                        long zeroQuantity, long positiveCancellation, long missingCustomer) {}
    private final List<Transaction> rows;
    private final Audit audit;
    private final LocalDate first, last;
    private final List<String> countries;
    private RetailRepository(List<Transaction> rows, Audit audit) {
        this.rows = List.copyOf(rows); this.audit = audit;
        first = rows.stream().map(Transaction::date).min(LocalDate::compareTo).orElseThrow();
        last = rows.stream().map(Transaction::date).max(LocalDate::compareTo).orElseThrow();
        countries = rows.stream().map(Transaction::country).distinct().sorted().toList();
    }
    public List<Transaction> rows(){ return rows; }
    public Audit audit(){ return audit; }
    public LocalDate first(){ return first; }
    public LocalDate last(){ return last; }
    public List<String> countries(){ return countries; }

    public static RetailRepository load(Path path) throws IOException {
        var rows = new ArrayList<Transaction>();
        long raw=0, invalid=0, price=0, zero=0, cancel=0, missing=0;
        DateTimeFormatter date = DateTimeFormatter.ofPattern("M/d/uuuu H:mm", Locale.US);
        try (InputStream file = Files.newInputStream(path);
             InputStream data = path.toString().endsWith(".gz") ? new GZIPInputStream(file) : file;
             CsvReader csv = new CsvReader(new InputStreamReader(data, StandardCharsets.UTF_8))) {
            var header=csv.read();
            if(header == null || !header.equals(List.of("InvoiceNo","StockCode","Description","Quantity","InvoiceDate","UnitPrice","CustomerID","Country")))
                throw new IOException("Expected UCI Online Retail columns in source order.");
            List<String> r;
            while((r=csv.read())!=null) {
                raw++;
                try {
                    if(r.size()!=8 || r.get(0).isBlank() || r.get(1).isBlank() || r.get(7).isBlank()) { invalid++; continue; }
                    int q=Integer.parseInt(r.get(3));
                    BigDecimal p=new BigDecimal(r.get(5));
                    if(p.signum() <= 0){ price++; continue; }
                    if(q == 0){ zero++; continue; }
                    if(q>0 && r.get(0).toUpperCase(Locale.ROOT).startsWith("C")) { cancel++; continue; }
                    long units=p.movePointRight(4).longValueExact();
                    Math.multiplyExact(units,(long)q);
                    if(r.get(6).isBlank()) missing++;
                    rows.add(new Transaction(r.get(0),r.get(1),r.get(2).isBlank()?"Unspecified":r.get(2),q,
                        LocalDateTime.parse(r.get(4),date).toLocalDate(),units,r.get(6),r.get(7)));
                } catch (RuntimeException e) { invalid++; }
            }
        }
        if(rows.isEmpty()) throw new IOException("Dataset contains no valid rows.");
        return new RetailRepository(rows,new Audit(raw,rows.size(),invalid,price,zero,cancel,missing));
    }
}

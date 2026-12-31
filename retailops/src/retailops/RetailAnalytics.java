package retailops;

import java.time.*;
import java.util.*;
import java.util.stream.*;
import static retailops.Json.obj;

/** Immutable source, local request aggregates: safe for concurrent read-only requests. */
public final class RetailAnalytics {
    public record Filter(LocalDate from, LocalDate to, String country, int leadDays, int bufferDays) {
        public Filter {
            Objects.requireNonNull(from); Objects.requireNonNull(to); Objects.requireNonNull(country);
            if(from.isAfter(to)) throw new IllegalArgumentException("Start date must not follow end date.");
            if(leadDays<1 || leadDays>90 || bufferDays<0 || bufferDays>30) throw new IllegalArgumentException("Lead 1–90 days; buffer 0–30 days.");
        }
        public boolean includes(Transaction t) {
            return !t.date().isBefore(from) && !t.date().isAfter(to) && (country.equals("All") || country.equals(t.country()));
        }
    }
    private static final class Totals {
        long gross, returns, soldUnits, returnedUnits, lines;
        final Set<String> invoices=new HashSet<>();
        void add(Transaction t) {
            lines++;
            if(t.sale()){gross+=t.signedAmount(); soldUnits+=t.quantity(); invoices.add(t.invoice());}
            else {returns-=t.signedAmount(); returnedUnits-=t.quantity();}
        }
        long net(){return gross-returns;}
    }
    private static final class Product {
        final Totals totals = new Totals(); String name=""; long trailingUnits;
    }
    private static final class Customer {
        LocalDate last; long spend; final Set<String> invoices=new HashSet<>();
        void add(Transaction t){ if(t.sale()){spend+=t.signedAmount(); invoices.add(t.invoice()); if(last==null||t.date().isAfter(last))last=t.date();} }
    }
    private final RetailRepository repo;
    public RetailAnalytics(RetailRepository repo){this.repo=repo;}
    private static double pounds(long x){ return x/10000.0; }
    private static double rate(long part,long whole){return whole==0?0:100.0*part/whole;}
    private static Map<String,Object> totals(Totals a){
        return obj("gross",pounds(a.gross),"returns",pounds(a.returns),"net",pounds(a.net()),"orders",a.invoices.size(),
            "soldUnits",a.soldUnits,"returnedUnits",a.returnedUnits,"returnRate",rate(a.returns,a.gross),
            "averageOrder",a.invoices.isEmpty()?0:pounds(a.gross)/a.invoices.size(),"lines",a.lines);
    }
    public Map<String,Object> metadata(){
        var a=repo.audit();
        return obj("first",repo.first(),"last",repo.last(),"countries",repo.countries(),"audit",
            obj("raw",a.raw(),"accepted",a.accepted(),"invalid",a.invalid(),"nonPositivePrice",a.nonPositivePrice(),
            "zeroQuantity",a.zeroQuantity(),"positiveCancellation",a.positiveCancellation(),"missingCustomer",a.missingCustomer()));
    }
    public Map<String,Object> evaluate(Filter f) {
        if(!f.country().equals("All")&&!repo.countries().contains(f.country()))throw new IllegalArgumentException("Unknown country.");
        Totals all=new Totals();
        Map<YearMonth,Totals> months=new TreeMap<>();
        Map<String,Totals> countries=new HashMap<>();
        Map<String,Product> products=new HashMap<>();
        Map<String,Customer> customers=new HashMap<>();
        LocalDate trailingStart=f.to().minusDays(27);
        if(trailingStart.isBefore(f.from())) trailingStart=f.from();
        if(trailingStart.isBefore(repo.first())) trailingStart=repo.first();
        long observedDays=Math.max(1,java.time.temporal.ChronoUnit.DAYS.between(trailingStart,f.to())+1);
        for(var t:repo.rows()){
            if(!f.includes(t))continue;
            all.add(t);
            months.computeIfAbsent(YearMonth.from(t.date()),k->new Totals()).add(t);
            countries.computeIfAbsent(t.country(),k->new Totals()).add(t);
            var p=products.computeIfAbsent(t.sku(),k->new Product());
            p.totals.add(t);
            if(p.name.isEmpty() || p.name.equals("Unspecified"))p.name=t.description();
            if(t.sale() && t.merchandise() && !t.date().isBefore(trailingStart))p.trailingUnits+=t.quantity();
            if(!t.customer().isBlank())customers.computeIfAbsent(t.customer(),k->new Customer()).add(t);
        }
        var monthRows=months.entrySet().stream().map(e->obj("month",e.getKey(),"net",pounds(e.getValue().net()),
                "gross",pounds(e.getValue().gross),"returns",pounds(e.getValue().returns))).toList();
        var countryRows=countries.entrySet().stream().sorted(Comparator.<Map.Entry<String,Totals>>comparingLong(e->e.getValue().net()).reversed().thenComparing(Map.Entry::getKey)).limit(15)
            .map(e->obj("country",e.getKey(),"net",pounds(e.getValue().net()),"orders",e.getValue().invoices.size())).toList();
        var productRows=products.entrySet().stream().sorted(Comparator.<Map.Entry<String,Product>>comparingLong(e->e.getValue().totals.net()).reversed().thenComparing(Map.Entry::getKey)).limit(25)
            .map(e->obj("sku",e.getKey(),"name",e.getValue().name,"net",pounds(e.getValue().totals.net()),"gross",pounds(e.getValue().totals.gross),
            "returnRate",rate(e.getValue().totals.returns,e.getValue().totals.gross),"sold",e.getValue().totals.soldUnits)).toList();
        var reorderRows=products.entrySet().stream().filter(e->e.getValue().trailingUnits>0)
            .sorted(Comparator.<Map.Entry<String,Product>>comparingLong(e->e.getValue().trailingUnits).reversed().thenComparing(Map.Entry::getKey)).limit(25)
            .map(e->{var p=e.getValue(); double daily=p.trailingUnits/(double)observedDays;
                return obj("sku",e.getKey(),"name",p.name,"units",p.trailingUnits,"daily",daily,"coverageUnits",(long)Math.ceil(daily*(f.leadDays()+f.bufferDays())));}).toList();
        Map<String,Long> segments=new LinkedHashMap<>();
        for(String x:List.of("Loyal active","Recent new","At risk","Other active"))segments.put(x,0L);
        long known=0;
        for(var c:customers.values()){
            if(c.last==null)continue;
            known++;
            long days=java.time.temporal.ChronoUnit.DAYS.between(c.last,f.to());
            String label=days>90?"At risk":c.invoices.size()>=4?"Loyal active":days<=30 && c.invoices.size()==1?"Recent new":"Other active";
            segments.merge(label,1L,Long::sum);
        }
        var segRows=segments.entrySet().stream().map(e->obj("segment",e.getKey(),"customers",e.getValue())).toList();
        return obj("summary",totals(all),"monthly",monthRows,"countries",countryRows,"products",productRows,
            "replenishment",reorderRows,"lookbackDays",observedDays,"segments",segRows,"knownCustomers",known,
            "filter",obj("from",f.from(),"to",f.to(),"country",f.country(),"leadDays",f.leadDays(),"bufferDays",f.bufferDays()));
    }
    public String productsCsv(Filter f){
        var buffer=new StringBuilder("sku,description,net_gbp,gross_gbp,return_rate_pct,sold_units\n");
        @SuppressWarnings("unchecked") var rows=(List<Map<String,Object>>)evaluate(f).get("products");
        for(var row:rows){buffer.append(escape(row.get("sku"))).append(',').append(escape(row.get("name"))).append(',')
            .append(row.get("net")).append(',').append(row.get("gross")).append(',').append(row.get("returnRate")).append(',').append(row.get("sold")).append('\n');}
        return buffer.toString();
    }
    private static String escape(Object x){
        String s=x.toString();
        if(!s.isEmpty() && "=+-@\t\r".indexOf(s.charAt(0))>=0)s="'"+s; // spreadsheet formula injection mitigation
        return "\""+s.replace("\"","\"\"")+"\"";
    }
}

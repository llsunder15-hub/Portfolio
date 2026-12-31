package retailops;
import java.io.*;
import java.nio.file.*;
import java.time.*;
import java.util.*;
import java.net.*;
import java.net.http.*;
import java.util.concurrent.ExecutorService;
public class RetailOpsTest {
    static void check(boolean b,String msg){if(!b)throw new AssertionError(msg);}
    public static void main(String[] args)throws Exception{
        try(var csv=new CsvReader(new StringReader("one,\"two,three\",\"a\"\"b\"\r\n4,5,6\n"))){
            check(csv.read().equals(List.of("one","two,three","a\"b")),"CSV escaping");
            check(csv.read().equals(List.of("4","5","6")),"CSV newline");check(csv.read()==null,"EOF");
        }
        Path fixture=Files.createTempFile("retail-test",".csv");
        try {
            Files.writeString(fixture,"InvoiceNo,StockCode,Description,Quantity,InvoiceDate,UnitPrice,CustomerID,Country\n"+
                "1,100,Item,2,12/1/2010 8:26,5.25,123,UK\n"+
                "1,101,Other,1,12/1/2010 8:26,2,123,UK\n"+
                "C2,100,Item,-1,12/2/2010 8:26,5.25,,UK\n"+
                "3,100,Item,1,12/2/2010 8:26,0,123,UK\n"+
                "4,100,Item,2,12/2/2010 8:26,5.25,124,France\n");
            var r=RetailRepository.load(fixture);check(r.audit().accepted()==4,"accepted");check(r.audit().nonPositivePrice()==1,"excluded");
            var a=new RetailAnalytics(r);var f=new RetailAnalytics.Filter(LocalDate.parse("2010-12-01"),LocalDate.parse("2010-12-02"),"UK",14,7);
            Map<?,?> k=(Map<?,?>)a.evaluate(f).get("summary");
            check(k.get("gross").equals(12.5),"gross");check(k.get("returns").equals(5.25),"returns");check(k.get("net").equals(7.25),"net");
            check(k.get("orders").equals(1),"invoice deduplication");check(a.productsCsv(f).contains("100"),"CSV export");
            try{new RetailAnalytics.Filter(f.to(),f.from(),"UK",14,7);throw new AssertionError("bad date accepted");}catch(IllegalArgumentException expected){}
        }finally{Files.deleteIfExists(fixture);}
        var real=RetailRepository.load(Path.of("data/online_retail.csv.gz"));
        check(real.audit().raw()==541909,"source count");check(real.audit().accepted()+real.audit().invalid()+real.audit().nonPositivePrice()+real.audit().zeroQuantity()+real.audit().positiveCancellation()==real.audit().raw(),"row conservation");
        var a=new RetailAnalytics(real);var res=a.evaluate(new RetailAnalytics.Filter(real.first(),real.last(),"All",14,7));
        System.out.println(Json.encode(a.metadata()));System.out.println(Json.encode(res.get("summary")));
        check(((Number)((Map<?,?>)res.get("summary")).get("net")).doubleValue()>0,"real net positive");
        var server=new Server(real,Path.of("web")).start(0);
        try {
            String url="http://127.0.0.1:"+server.getAddress().getPort();
            var client=HttpClient.newHttpClient();
            var health=client.send(HttpRequest.newBuilder(URI.create(url+"/api/health")).GET().build(),HttpResponse.BodyHandlers.ofString());
            check(health.statusCode()==200 && health.body().contains("539392"),"health endpoint");
            var dashboard=client.send(HttpRequest.newBuilder(URI.create(url+"/api/dashboard?from=2011-01-01&to=2011-01-31&country=United+Kingdom")).GET().build(),HttpResponse.BodyHandlers.ofString());
            check(dashboard.statusCode()==200 && dashboard.body().contains("434308.3"),"filtered endpoint");
            var invalid=client.send(HttpRequest.newBuilder(URI.create(url+"/api/dashboard?to=2000-01-01")).GET().build(),HttpResponse.BodyHandlers.ofString());
            check(invalid.statusCode()==400,"invalid date HTTP 400");
            var export=client.send(HttpRequest.newBuilder(URI.create(url+"/api/products.csv")).GET().build(),HttpResponse.BodyHandlers.ofString());
            check(export.statusCode()==200 && export.body().startsWith("sku,description"),"HTTP export");
            var home=client.send(HttpRequest.newBuilder(URI.create(url+"/")).GET().build(),HttpResponse.BodyHandlers.ofString());
            check(home.statusCode()==200 && home.body().contains("Retail performance"),"dashboard route");
            var wrongMethod=client.send(HttpRequest.newBuilder(URI.create(url+"/api/health")).POST(HttpRequest.BodyPublishers.noBody()).build(),HttpResponse.BodyHandlers.ofString());
            check(wrongMethod.statusCode()==405,"method validation");
        } finally {
            server.stop(0);
            ((ExecutorService)server.getExecutor()).shutdownNow();
        }
        System.out.println("PASS: all Java assertions and HTTP integration checks");
    }
}

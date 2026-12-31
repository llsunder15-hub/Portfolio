package retailops;

import com.sun.net.httpserver.*;
import java.net.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.nio.file.*;
import java.time.*;
import java.util.*;
import java.util.concurrent.Executors;
import static retailops.Json.obj;

public final class Server {
    private final RetailAnalytics analytics;
    private final RetailRepository repo;
    private final Path web;
    public Server(RetailRepository repo,Path web){this.repo=repo;this.analytics=new RetailAnalytics(repo);this.web=web;}
    private RetailAnalytics.Filter filter(HttpExchange x){
        Map<String,String> q=new HashMap<>();
        String query=x.getRequestURI().getRawQuery();
        if(query!=null)for(String pair:query.split("&")){
            var parts=pair.split("=",2); if(parts.length==2)q.put(URLDecoder.decode(parts[0],StandardCharsets.UTF_8),URLDecoder.decode(parts[1],StandardCharsets.UTF_8));
        }
        LocalDate from=LocalDate.parse(q.getOrDefault("from",repo.first().toString()));
        LocalDate to=LocalDate.parse(q.getOrDefault("to",repo.last().toString()));
        if(from.isBefore(repo.first())||to.isAfter(repo.last()))throw new IllegalArgumentException("Date range must be within dataset.");
        return new RetailAnalytics.Filter(from,to,q.getOrDefault("country","All"),
            Integer.parseInt(q.getOrDefault("lead","14")),Integer.parseInt(q.getOrDefault("buffer","7")));
    }
    private static void send(HttpExchange x,int code,String type,byte[] data)throws IOException{
        x.getResponseHeaders().set("Content-Type",type);
        x.getResponseHeaders().set("X-Content-Type-Options","nosniff");
        x.getResponseHeaders().set("Cache-Control","no-store");
        x.sendResponseHeaders(code,data.length);
        try(var out=x.getResponseBody()){out.write(data);}
    }
    private void json(HttpExchange x,int code,Object v)throws IOException{send(x,code,"application/json; charset=utf-8",Json.encode(v).getBytes(StandardCharsets.UTF_8));}
    private void route(HttpExchange x)throws IOException{
        try{
            if(!x.getRequestMethod().equals("GET")){x.getResponseHeaders().set("Allow","GET");json(x,405,obj("error","GET only"));return;}
            switch(x.getRequestURI().getPath()){
                case "/api/health" -> json(x,200,obj("status","ok","rows",repo.audit().accepted()));
                case "/api/meta" -> json(x,200,analytics.metadata());
                case "/api/dashboard" -> json(x,200,analytics.evaluate(filter(x)));
                case "/api/products.csv" -> {
                    x.getResponseHeaders().set("Content-Disposition","attachment; filename=retailops-products.csv");
                    send(x,200,"text/csv; charset=utf-8",analytics.productsCsv(filter(x)).getBytes(StandardCharsets.UTF_8));
                }
                case "/", "/index.html" -> asset(x,"index.html","text/html");
                case "/app.js" -> asset(x,"app.js","text/javascript");
                case "/style.css" -> asset(x,"style.css","text/css");
                default -> json(x,404,obj("error","Route not found"));
            }
        }catch(IllegalArgumentException | java.time.DateTimeException e){json(x,400,obj("error",e.getMessage()));}
        catch(Exception e){System.err.println(e);json(x,500,obj("error","Unexpected server error"));}
        finally{x.close();}
    }
    private void asset(HttpExchange x,String file,String type)throws IOException{
        send(x,200,type+"; charset=utf-8",Files.readAllBytes(web.resolve(file)));
    }
    public HttpServer start(int port)throws IOException{
        HttpServer server=HttpServer.create(new InetSocketAddress("127.0.0.1",port),0);
        server.createContext("/",this::route);server.setExecutor(Executors.newFixedThreadPool(4));server.start();return server;
    }
    public static void main(String[] args)throws Exception{
        Path file=Path.of(args.length>0?args[0]:"data/online_retail.csv.gz");
        int port=args.length>1?Integer.parseInt(args[1]):8080;
        if(port<1||port>65535)throw new IllegalArgumentException("Port must be 1–65535");
        var repository=RetailRepository.load(file);
        System.out.printf("Loaded %,d accepted rows out of %,d source rows.%n",repository.audit().accepted(),repository.audit().raw());
        new Server(repository,Path.of("web")).start(port);
        System.out.println("RetailOps running at http://127.0.0.1:"+port);
    }
}

package retailops;
import java.util.*;

public final class Json {
    private Json(){}
    public static String encode(Object v) {
        if(v == null) return "null";
        if(v instanceof Number n) {
            if((n instanceof Double || n instanceof Float) && !Double.isFinite(n.doubleValue())) return "null";
            return n.toString();
        }
        if(v instanceof Boolean b) return b.toString();
        if(v instanceof Map<?,?> m) {
            var list = new ArrayList<String>();
            m.forEach((k,x)->list.add(quote(k.toString())+":"+encode(x)));
            return "{"+String.join(",",list)+"}";
        }
        if(v instanceof Iterable<?> i) {
            var list=new ArrayList<String>(); for(Object x:i) list.add(encode(x));
            return "["+String.join(",",list)+"]";
        }
        return quote(v.toString());
    }
    public static Map<String,Object> obj(Object... pairs) {
        Map<String,Object> m=new LinkedHashMap<>();
        for(int i=0;i<pairs.length;i+=2) m.put(pairs[i].toString(),pairs[i+1]);
        return m;
    }
    public static String quote(String value) {
        StringBuilder b=new StringBuilder("\"");
        for(char c:value.toCharArray()) switch(c){
            case '"' -> b.append("\\\""); case '\\' -> b.append("\\\\"); case '\n' -> b.append("\\n");
            case '\r' -> b.append("\\r"); case '\t' -> b.append("\\t");
            default -> { if(c<32)b.append(String.format("\\u%04x",(int)c)); else b.append(c); }
        }
        return b.append('"').toString();
    }
}

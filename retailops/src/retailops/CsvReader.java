package retailops;

import java.io.*;
import java.util.*;

/** Streaming RFC 4180-style CSV with quoted fields, escaped quotes and embedded newlines. */
public final class CsvReader implements AutoCloseable {
    private final PushbackReader in;
    public CsvReader(Reader source) { in = new PushbackReader(new BufferedReader(source), 1); }
    public List<String> read() throws IOException {
        var values = new ArrayList<String>(); var field = new StringBuilder();
        boolean quoted = false, seen = false;
        int ch;
        while ((ch = in.read()) != -1) {
            seen = true;
            if (quoted) {
                if (ch == '"') {
                    int n = in.read();
                    if (n == '"') field.append('"');
                    else { quoted = false; if(n != -1) in.unread(n); }
                } else field.append((char) ch);
            } else if (ch == '"' && field.length() == 0) quoted = true;
            else if(ch == ',') { values.add(field.toString()); field.setLength(0); }
            else if(ch == '\n' || ch == '\r') {
                if(ch == '\r') { int n = in.read(); if(n != '\n' && n != -1) in.unread(n); }
                values.add(field.toString()); return values;
            } else field.append((char)ch);
        }
        if(quoted) throw new IOException("Unclosed quoted field");
        if(!seen) return null;
        values.add(field.toString()); return values;
    }
    public void close() throws IOException { in.close(); }
}

import kotlin.Unit;
import kotlin.coroutines.EmptyCoroutineContext;
import kotlin.jvm.functions.Function2;
import org.polyfrost.polyplus.libs.coroutines.BuildersKt;
import org.polyfrost.polyplus.libs.ktor.client.HttpClient;
import org.polyfrost.polyplus.libs.ktor.client.HttpClientKt;
import org.polyfrost.polyplus.libs.ktor.client.engine.cio.CIO;
import org.polyfrost.polyplus.libs.ktor.client.plugins.HttpTimeoutKt;
import org.polyfrost.polyplus.libs.ktor.client.request.HttpRequestBuilder;
import org.polyfrost.polyplus.libs.ktor.client.request.HttpRequestKt;
import org.polyfrost.polyplus.libs.ktor.client.statement.HttpResponse;
import org.polyfrost.polyplus.libs.ktor.client.statement.HttpResponseKt;
import org.polyfrost.polyplus.libs.ktor.client.statement.HttpStatement;
import org.polyfrost.polyplus.libs.ktor.http.ContentType;
import org.polyfrost.polyplus.libs.ktor.http.HttpMethod;
import org.polyfrost.polyplus.libs.ktor.http.content.TextContent;
import webcraft.net.BrowserFetch;

/**
 * Runs PolyPlus's own relocated Ktor client (HttpClient(CIO) + HttpTimeout, as LegalDocuments builds it)
 * with the NET1-ported CIOEngine first on the class path and a JVM BrowserFetch double standing in
 * for the browser. Shows that Ktor accepts the HttpResponseData the port builds, for GET and POST.
 */
public class NET1Test {
    static Object block(Function2<Object, Object, Object> f) throws Exception {
        @SuppressWarnings({"unchecked", "rawtypes"})
        Object r = BuildersKt.runBlocking(EmptyCoroutineContext.INSTANCE, (Function2) f);
        return r;
    }

    static void run(HttpClient client, String method, String url, String jsonBody) throws Exception {
        HttpRequestBuilder b = new HttpRequestBuilder();
        HttpRequestKt.url(b, url);
        b.setMethod(method.equals("POST") ? HttpMethod.Companion.getPost() : HttpMethod.Companion.getGet());
        b.getHeaders().append("Accept", "application/json");
        if (jsonBody != null) b.setBody(new TextContent(jsonBody, ContentType.Application.INSTANCE.getJson(), null));
        HttpStatement st = new HttpStatement(b, client);
        try {
            HttpResponse resp = (HttpResponse) block((scope, cont) -> st.execute((kotlin.coroutines.Continuation) cont));
            String text = (String) block((scope, cont) -> HttpResponseKt.bodyAsText(resp, java.nio.charset.StandardCharsets.UTF_8, (kotlin.coroutines.Continuation) cont));
            System.out.println("== " + method + " " + url);
            if (BrowserFetch.lastHeaders == null) System.out.println("   (fetch() not used: the jar's CIOEngine opened its own socket)");
            else {
                System.out.println("   sent to fetch(): " + BrowserFetch.lastMethod + " " + BrowserFetch.lastUrl);
                for (String l : BrowserFetch.lastHeaders.split("\n")) if (!l.isEmpty()) System.out.println("     | " + l);
            }
            System.out.println("   Ktor HttpResponse: status=" + resp.getStatus() + " content-type=" + resp.getHeaders().get("Content-Type")
                    + " bodyAsText.length=" + text.length());
            System.out.println("   body starts: " + text.substring(0, Math.min(90, text.length())).replace('\n', ' '));
        } catch (Throwable t) {
            System.out.println("== " + method + " " + url + " -> " + t);
        }
    }

    public static void main(String[] a) throws Exception {
        HttpClient client = HttpClientKt.HttpClient(CIO.INSTANCE, cfg -> {
            cfg.install((org.polyfrost.polyplus.libs.ktor.client.plugins.HttpClientPlugin) HttpTimeoutKt.getHttpTimeout(), t -> {
                ((org.polyfrost.polyplus.libs.ktor.client.plugins.HttpTimeoutConfig) t).setRequestTimeoutMillis(15000L);
                return Unit.INSTANCE;
            });
            return Unit.INSTANCE;
        });
        System.out.println("engine class: " + client.getEngine().getClass().getName()
                + " from " + client.getEngine().getClass().getProtectionDomain().getCodeSource().getLocation());
        run(client, "GET", "https://data-v2.polyfrost.org/oneclient/tos.json", null);
        run(client, "GET", "https://status.polyfrost.org/index.json", null);
        run(client, "POST", "https://plus.polyfrost.org/account/login?username=NET1test&serverId=0", "{}");
        client.close();
    }
}

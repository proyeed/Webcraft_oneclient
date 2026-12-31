/*
 * Decompiled with CFR 0.152.
 * 
 * Could not load the following classes:
 *  org.apache.logging.log4j.LogManager
 *  org.apache.logging.log4j.Logger
 *  org.jetbrains.annotations.ApiStatus$Experimental
 *  org.jetbrains.annotations.Nullable
 *  org.polyfrost.oneconfig.api.platform.v1.DesktopHelper
 *  org.polyfrost.oneconfig.utils.v1.Multithreading
 */
package org.polyfrost.oneconfig.utils.v1;

import java.io.BufferedReader;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.InputStreamReader;
import java.io.OutputStream;
import java.net.HttpURLConnection;
import java.net.URI;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.Collections;
import java.util.Map;
import java.util.concurrent.CompletableFuture;
import java.util.zip.GZIPInputStream;
import org.apache.logging.log4j.LogManager;
import org.apache.logging.log4j.Logger;
import org.jetbrains.annotations.ApiStatus;
import org.jetbrains.annotations.Nullable;
import org.polyfrost.oneconfig.api.platform.v1.DesktopHelper;
import org.polyfrost.oneconfig.utils.v1.Multithreading;

public final class NetworkUtils {
    private static final Logger LOGGER = LogManager.getLogger((String)"OneConfig/Network");
    public static final String DEF_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/114.0.0.0 Safari/537.36";

    private NetworkUtils() {
    }

    @Nullable
    public static String getString(String url, String userAgent, int timeout, boolean useCaches) {
        StringBuilder sb = new StringBuilder();
        try (BufferedReader input = new BufferedReader(new InputStreamReader(NetworkUtils.setupConnection(url, userAgent, timeout, useCaches), StandardCharsets.UTF_8));){
            String line;
            while ((line = input.readLine()) != null) {
                sb.append(line).append('\n');
            }
        }
        catch (Exception e) {
            LOGGER.error("Failed to getString from {}", new Object[]{url, e});
            return null;
        }
        return sb.toString();
    }

    @Nullable
    public static String getString(String url) {
        return NetworkUtils.getString(url, DEF_AGENT, 5000, false);
    }

    /*
     * WARNING - Removed try catching itself - possible behaviour change.
     */
    @Nullable
    @ApiStatus.Experimental
    public static String post(String url, byte[] body, String contentType, Map<String, String> headers, int timeoutMillis) {
        String string;
        HttpURLConnection connection = null;
        try {
            connection = (HttpURLConnection)new URL(url).openConnection();
            connection.setRequestMethod("POST");
            connection.setUseCaches(false);
            connection.setDoOutput(true);
            connection.setReadTimeout(timeoutMillis);
            connection.setConnectTimeout(timeoutMillis);
            connection.setRequestProperty("User-Agent", DEF_AGENT);
            connection.setRequestProperty("Content-Type", contentType);
            for (Map.Entry<String, String> header : headers.entrySet()) {
                connection.setRequestProperty(header.getKey(), header.getValue());
            }
            connection.setFixedLengthStreamingMode(body.length);
            try (OutputStream out = connection.getOutputStream();){
                out.write(body);
            }
            int status = connection.getResponseCode();
            if (status < 200 || status >= 300) {
                InputStream error = connection.getErrorStream();
                String message = error == null ? "" : NetworkUtils.readBody(connection, error);
                LOGGER.error("POST to {} failed with HTTP {}: {}", new Object[]{url, status, message});
                String string2 = null;
                return string2;
            }
            string = NetworkUtils.readBody(connection, connection.getInputStream());
            return string;
        }
        catch (Exception e) {
            LOGGER.error("Failed to POST to {}", new Object[]{url, e});
            string = null;
            return string;
        }
        finally {
            if (connection != null) {
                connection.disconnect();
            }
        }
    }

    @Nullable
    @ApiStatus.Experimental
    public static String post(String url, byte[] body, String contentType, Map<String, String> headers) {
        return NetworkUtils.post(url, body, contentType, headers, 10000);
    }

    @Nullable
    @ApiStatus.Experimental
    public static String post(String url, byte[] body, String contentType) {
        return NetworkUtils.post(url, body, contentType, Collections.emptyMap(), 10000);
    }

    @Nullable
    @ApiStatus.Experimental
    public static String postJson(String url, String json, Map<String, String> headers, int timeoutMillis) {
        return NetworkUtils.post(url, json.getBytes(StandardCharsets.UTF_8), "application/json; charset=utf-8", headers, timeoutMillis);
    }

    @Nullable
    @ApiStatus.Experimental
    public static String postJson(String url, String json, Map<String, String> headers) {
        return NetworkUtils.postJson(url, json, headers, 10000);
    }

    @Nullable
    @ApiStatus.Experimental
    public static String postJson(String url, String json) {
        return NetworkUtils.postJson(url, json, Collections.emptyMap(), 10000);
    }

    @ApiStatus.Experimental
    public static CompletableFuture<@Nullable String> postAsync(String url, byte[] body, String contentType, Map<String, String> headers, int timeoutMillis) {
        return CompletableFuture.supplyAsync(() -> NetworkUtils.post(url, body, contentType, headers, timeoutMillis), Multithreading.getExecutor());
    }

    @ApiStatus.Experimental
    public static CompletableFuture<@Nullable String> postAsync(String url, byte[] body, String contentType, Map<String, String> headers) {
        return NetworkUtils.postAsync(url, body, contentType, headers, 10000);
    }

    @ApiStatus.Experimental
    public static CompletableFuture<@Nullable String> postAsync(String url, byte[] body, String contentType) {
        return NetworkUtils.postAsync(url, body, contentType, Collections.emptyMap(), 10000);
    }

    private static String readBody(HttpURLConnection connection, InputStream raw) throws IOException {
        try (InputStream stream = "gzip".equalsIgnoreCase(connection.getContentEncoding()) ? new GZIPInputStream(raw) : raw;){
            int read;
            ByteArrayOutputStream out = new ByteArrayOutputStream();
            byte[] buffer = new byte[8192];
            while ((read = stream.read(buffer)) != -1) {
                out.write(buffer, 0, read);
            }
            String string = new String(out.toByteArray(), StandardCharsets.UTF_8);
            return string;
        }
    }

    public static boolean downloadFile(String url, Path path, String userAgent, int timeout, boolean useCaches) {
        try (InputStream stream = NetworkUtils.setupConnection(url, userAgent, timeout, useCaches);){
            Files.copy(stream, path, StandardCopyOption.REPLACE_EXISTING);
        }
        catch (Exception e) {
            LOGGER.error("Failed to download file from {}", new Object[]{url, e});
            return false;
        }
        return true;
    }

    public static boolean downloadFile(String url, Path path) {
        return NetworkUtils.downloadFile(url, path, DEF_AGENT, 5000, false);
    }

    public static void browseLink(String uri) {
        DesktopHelper.browse((URI)URI.create(uri));
    }

    public static InputStream setupConnection(String url) throws IOException {
        return NetworkUtils.setupConnection(url, DEF_AGENT, 5000, false);
    }

    public static InputStream setupConnection(String url, String userAgent, int timeout, boolean useCaches) throws IOException {
        HttpURLConnection connection = (HttpURLConnection)new URL(url).openConnection();
        connection.setRequestMethod("GET");
        connection.setUseCaches(useCaches);
        connection.addRequestProperty("User-Agent", userAgent);
        connection.setReadTimeout(timeout);
        connection.setConnectTimeout(timeout);
        connection.setDoOutput(true);
        InputStream stream = connection.getInputStream();
        return "gzip".equalsIgnoreCase(connection.getContentEncoding()) ? new GZIPInputStream(stream) : stream;
    }
}

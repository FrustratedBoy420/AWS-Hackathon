package in.miraaz.mobile;

import java.net.URI;
import java.util.Locale;

/** Only one exact app origin is allowed per connection, including for PDF export. */
final class Endpoint {
    static final String USB = "http://127.0.0.1:8765";
    static final String SAMPLE = "https://sample.miraaz.invalid";

    static String https(String input) {
        try {
            URI u = URI.create(input.trim());
            String path = u.getRawPath();
            int port = u.getPort();
            if (!"https".equalsIgnoreCase(u.getScheme()) || u.getHost() == null
                    || u.getUserInfo() != null || u.getRawQuery() != null
                    || u.getRawFragment() != null || !(path.isEmpty() || path.equals("/"))
                    || port == 0 || port > 65535) return null;
            String origin = "https://" + u.getHost().toLowerCase(Locale.ROOT)
                    + (port == -1 || port == 443 ? "" : ":" + port);
            return SAMPLE.equals(origin) ? null : origin;
        } catch (IllegalArgumentException error) {
            return null;
        }
    }

    static boolean matches(String origin, String url) {
        return origin != null && url != null && (url.equals(origin) || url.startsWith(origin + "/"));
    }

    static boolean pdf(String origin, String url) {
        return !SAMPLE.equals(origin) && matches(origin, url)
                && url.substring(origin.length()).matches(
                        "/api/sessions/[a-zA-Z0-9_-]{1,128}/recipe[.]pdf[?]lang=(en|hi|ur)");
    }
}

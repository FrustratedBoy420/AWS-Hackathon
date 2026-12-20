package in.miraaz.mobile;

public final class EndpointTest {
    public static void main(String[] args) {
        String origin = Endpoint.https(" https://COOK.example.org:443/ ");
        assert "https://cook.example.org".equals(origin);
        assert "https://host:8765".equals(Endpoint.https("https://host:8765/"));
        for (String value : new String[]{"http://host", "javascript:alert(1)", "https://user@host",
                "https://host?x", "https://host/path", "file:///tmp", "https://host:65536",
                "https://host/#abc", Endpoint.SAMPLE, ""}) {
            assert Endpoint.https(value) == null : value;
        }
        assert Endpoint.matches(origin, origin + "/");
        assert !Endpoint.matches(origin, origin + ".example.net/");
        assert !Endpoint.matches(origin, origin + "@example.net/");
        String path = "/api/sessions/abc012/recipe.pdf?lang=hi";
        assert Endpoint.pdf(Endpoint.USB, Endpoint.USB + path);
        assert Endpoint.pdf(origin, origin + path);
        assert !Endpoint.pdf(origin, Endpoint.USB + path);
        assert !Endpoint.pdf(Endpoint.SAMPLE, Endpoint.SAMPLE + path);
        assert !Endpoint.pdf(origin, origin + path + "&other=1");
        assert !Endpoint.pdf(origin, origin + "/api/sessions/abc012/cover");
        assert !Endpoint.pdf(origin, null);
    }
}

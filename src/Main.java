public class Main {
    public static void main(String[] args) {
        String event = args[0]; int n = Integer.parseInt(args[1]); long r = 0;
        switch (event) {
            case "startup": r = 42; break;
            case "integer":
                r = 1; for (int i=0; i<n; i++) r=(r*251+17)%65521; break;
            case "gcd":
                for (int i=1; i<=n; i++) {
                    int a=(i*73)%65521+1, b=(i*97)%65521+1;
                    while (b!=0) { int t=a%b; a=b; b=t; } r+=a;
                } break;
            case "sieve":
                byte[] m = new byte[n+1];
                for (int p=2; p*p<=n; p++) if (m[p]==0)
                    for (int j=p*p; j<=n; j+=p) m[j]=1;
                for (int i=2; i<=n; i++) if (m[i]==0) r++;
                break;
            default: System.exit(2);
        }
        System.out.println(r);
    }
}

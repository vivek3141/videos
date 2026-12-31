\\ gp -fq analytic_data.gp > analytic_data.csv
\\ Real slices of the continued Hasse-Weil L-functions (including bad primes)
default(realprecision,30)
{
  curves = [ellinit([-1,0]),ellinit([-1,1]),ellinit([-4,1])];
  L = vector(3,i,lfuninit(curves[i],[1,.95,0]));
  print("s,r0,r1,r2");
  for(n=20,380,
    s=n/200;
    v=vector(3,j,lfun(L[j],s));
    printf("%.3f,%.15f,%.15f,%.15f\n",s,v[1],v[2],v[3])
  )
}
quit

\\ Rebuild with PARI/GP 2.17: gp -fq residues_data.gp > residues_data.csv
\\ One output row per prime for the initial staircase. Afterwards, take a
\\ snapshot approximately once per horizontal pixel on the logarithmic axis.
\\ X is the last prime processed, including any primes excluded for a curve.
default(realprecision, 12);
{
  curves = [ellinit([-1,0]), ellinit([-1,1]), ellinit([-4,1])];
  running = [1.,1.,1.];
  previous = 0;
  print("X,r0,r1,r2");
  forprime(p = 3, 10^6,
    for(i=1,3,
      E = curves[i];
      if(E.disc % p, running[i] *= (p+1-ellap(E,p))/p)
    );
    if(p<=47 || log(p / max(1,previous)) >= 1/180 || p == 999983,
      print(p,",",running[1],",",running[2],",",running[3]);
      previous = p;
    )
  )
}
quit

#include <math.h>
#include <stdlib.h>
#include <string.h>
// position-based disk collisions with uniform radius r. P,V are n*2 doubles.
void resolve(double *P, double *V, int n, double r, double e, int passes){
    if(n<2) return; for(int i=0;i<2*n;i++) if(!(fabs(P[i])<1e5)) return;
    double cs = 2.0*r; double minx=1e18,miny=1e18,maxx=-1e18,maxy=-1e18;
    for(int i=0;i<n;i++){ if(P[2*i]<minx)minx=P[2*i]; if(P[2*i]>maxx)maxx=P[2*i]; if(P[2*i+1]<miny)miny=P[2*i+1]; if(P[2*i+1]>maxy)maxy=P[2*i+1]; }
    int gw=(int)((maxx-minx)/cs)+3, gh=(int)((maxy-miny)/cs)+3;
    int *head=(int*)malloc(sizeof(int)*gw*gh); int *next=(int*)malloc(sizeof(int)*n);
    for(int p=0;p<passes;p++){
        for(int i=0;i<gw*gh;i++) head[i]=-1;
        for(int i=0;i<n;i++){ int cx=(int)((P[2*i]-minx)/cs)+1, cy=(int)((P[2*i+1]-miny)/cs)+1; if(cx<1)cx=1; if(cx>gw-2)cx=gw-2; if(cy<1)cy=1; if(cy>gh-2)cy=gh-2; int c=cy*gw+cx; next[i]=head[c]; head[c]=i; }
        for(int i=0;i<n;i++){
            int cx=(int)((P[2*i]-minx)/cs)+1, cy=(int)((P[2*i+1]-miny)/cs)+1; if(cx<1)cx=1; if(cx>gw-2)cx=gw-2; if(cy<1)cy=1; if(cy>gh-2)cy=gh-2;
            for(int dy=-1;dy<=1;dy++) for(int dx=-1;dx<=1;dx++){
                int c=(cy+dy)*gw+(cx+dx);
                for(int j=head[c]; j>=0; j=next[j]){
                    if(j<=i) continue;
                    double ddx=P[2*j]-P[2*i], ddy=P[2*j+1]-P[2*i+1]; double d2=ddx*ddx+ddy*ddy;
                    if(d2>=cs*cs) continue;
                    double d=sqrt(d2); if(d<1e-6){ ddx=1; ddy=0; d=1e-6; }
                    double nx=ddx/d, ny=ddy/d; double ov=(cs-d)*0.5;
                    P[2*i]-=nx*ov; P[2*i+1]-=ny*ov; P[2*j]+=nx*ov; P[2*j+1]+=ny*ov;
                    if(p==0){
                        double rv=(V[2*j]-V[2*i])*nx+(V[2*j+1]-V[2*i+1])*ny;
                        if(rv<0){ double imp=-(1+e)*rv*0.5; V[2*i]-=imp*nx; V[2*i+1]-=imp*ny; V[2*j]+=imp*nx; V[2*j+1]+=imp*ny; }
                    }
                }
            }
        }
    }
    free(head); free(next);
}

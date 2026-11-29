// Exhaustive 4-creation phase-slot injection audit. No topology or lifetime solver.
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
using namespace std;
int main(){
 vector<array<int,4>> p;
 for(int a=0;a<8;a++)for(int b=0;b<8;b++)if(b!=a)for(int c=0;c<8;c++)if(c!=a&&c!=b)for(int d=0;d<8;d++)if(d!=a&&d!=b&&d!=c)p.push_back({a,b,c,d});
 long long hist[5]={},possible=0,targets=0,reachhist[5]={},matchhist[2][5]={}; int examples=0; long long timing_impossible=0,timing_possible=0;
 for(auto g:p)for(auto d:p){
  int m=0,orig[4]; bool good[4];
  for(int j=0;j<4;j++){int gp=g[d[j]/2],dp=d[g[j]/2];orig[j]=gp/2;good[j]=(gp/2==dp/2 && g[j]%2==gp%2 && d[j]%2==dp%2);m+=good[j];}
  hist[m]++;
  if(m<3)continue;
  for(int t=0;t<4;t++){
   if(m==3&&good[t])continue;
   targets++;int reach=1<<t,old=0;while(reach!=old){old=reach;for(int j=0;j<4;j++)if(j!=t&&((reach>>orig[j]&1)||(reach>>(g[j]/2)&1)||(reach>>(d[j]/2)&1)))reach|=1<<j;}
   int n=__builtin_popcount((unsigned)reach);reachhist[n]++;matchhist[m-3][n]++;
   if(n==4){possible++;if(m==4){
      // columns: lag of each consumed gamma (0..3) and delta (4..7) slot.
      long long v[4][8]={}; for(int j=0;j<4;j++){v[j][j]++;v[j][4+g[j]/2]++;v[j][4+j]--;v[j][d[j]/2]--;}
      // Exact fraction-free elimination of the target using the other rows.
      int used[3]={};int o[3],k=0;for(int j=0;j<4;j++)if(j!=t)o[k++]=j;
      for(int c=0;c<8;c++){int i=-1;for(int q=0;q<3;q++)if(!used[q]&&v[o[q]][c]!=0){i=q;break;}if(i<0)continue;used[i]=1;int z=o[i];for(int j=0;j<4;j++)if(j!=z){long long a=v[j][c], b=v[z][c];for(int k0=0;k0<8;k0++)v[j][k0]=b*v[j][k0]-a*v[z][k0];}}
      bool dep=true;for(int c=0;c<8;c++)if(v[t][c]!=0)dep=false;
      if(dep)timing_impossible++;else{timing_possible++;if(examples++<20){cout<<"example "<<t;for(int a:g)cout<<" "<<a;for(int a:d)cout<<" "<<a;cout<<" "<<m<<"\n";}}
   }}
  }
 }
 cout<<"injections "<<p.size()<<" pairs "<<p.size()*p.size()<<"\nmatchhist";for(auto h:hist)cout<<" "<<h;cout<<"\ntargets "<<targets<<" reachable";for(auto h:reachhist)cout<<" "<<h;cout<<"\nphase-port 3 matches";for(auto h:matchhist[0])cout<<" "<<h;cout<<"\nphase-port 4 matches";for(auto h:matchhist[1])cout<<" "<<h;cout<<"\nfull "<<possible<<"\ntiming dependent "<<timing_impossible<<" independent "<<timing_possible<<"\n";
}

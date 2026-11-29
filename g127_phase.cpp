// Exhaustive two-entry phase cover, four creation events. Relaxed timing over Q.
#include <algorithm>
#include <array>
#include <iostream>
#include <vector>
#include <fstream>
using namespace std;
int main(int argc,char**argv){
 vector<array<int,4>> p; for(int a=0;a<8;a++)for(int b=0;b<8;b++)if(b!=a)for(int c=0;c<8;c++)if(c!=a&&c!=b)for(int d=0;d<8;d++)if(d!=a&&d!=b&&d!=c)p.push_back({a,b,c,d});
 long long match[5]={},reach[5]={},full[5]={},timing[5]={},eligible=0; ofstream out(argc>1?argv[1]:"/tmp/g127_candidates.txt");
 for(auto g:p)for(auto d:p){int good=0,orig[4];for(int j=0;j<4;j++){int gp=g[d[j]/2],dp=d[g[j]/2];orig[j]=gp/2;if(gp/2==dp/2&&g[j]%2==gp%2&&d[j]%2==dp%2)good|=1<<j;}int n=__builtin_popcount((unsigned)good);match[n]++;if(n<2)continue;
 for(int t=0;t<4;t++)for(int u=t+1;u<4;u++){int entry=(1<<t)|(1<<u),clean=15^entry;if((good&clean)!=clean)continue;eligible++;int r=entry,old=0;while(r!=old){old=r;for(int j=0;j<4;j++)if((clean>>j&1)&&((r>>orig[j]&1)||(r>>(g[j]/2)&1)||(r>>(d[j]/2)&1)))r|=1<<j;}reach[__builtin_popcount((unsigned)r)]++;if(r!=15)continue;full[n]++;
 long long v[4][8]={};for(int j=0;j<4;j++){v[j][j]++;v[j][4+g[j]/2]++;v[j][4+j]--;v[j][d[j]/2]--;}
 int used=0;for(int c=0;c<8;c++){int z=-1;for(int j=0;j<4;j++)if((clean>>j&1)&&!(used>>j&1)&&v[j][c]){z=j;break;}if(z<0)continue;used|=1<<z;for(int j=0;j<4;j++)if(j!=z){long long a=v[j][c],b=v[z][c];for(int k=0;k<8;k++)v[j][k]=b*v[j][k]-a*v[z][k];}}
 bool ok=true;for(int j:{t,u})if(good>>j&1){bool nz=false;for(int c=0;c<8;c++)nz|=v[j][c]!=0;if(!nz)ok=false;}if(!ok)continue;timing[n]++;for(int a:g)out<<a<<' ';for(int a:d)out<<a<<' ';out<<t<<' '<<u<<'\n';
 }}
 cout<<"injections "<<p.size()<<" pairs "<<p.size()*p.size()<<" eligible "<<eligible<<"\n";for(auto z:{match,reach,full,timing}){for(int i=0;i<5;i++)cout<<z[i]<<' ';cout<<'\n';}
}

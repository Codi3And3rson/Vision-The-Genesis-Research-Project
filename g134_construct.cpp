// Construct delta slots from the ordinary mixed handshake equations, then
// exhaustively pair the remaining delta birth slots into annihilations.
#include <bits/stdc++.h>
using namespace std; using U=uint64_t;
int M,N,E,side; long long roots=0,dead=0,assigns=0,fullcover=0,pairs=0,valid=0,covered=0,full=0,budget=0,limited=0; int best=100;
vector<int> g,d; mt19937 rng(134003);set<vector<int>> saved;
int bp(int x){int s=x/side,v=x%side;return (1-s)*side+(v/4)*4+(v%2)*2+(v%4)/2;}
int cover(){U z=(1ull<<E)-1;for(int k=0;k<M;k++)for(int j=0;j<M;j++)if((z>>(g[j]/2)&1)||(z>>(d[j]/2)&1))z|=1ull<<j;return __builtin_popcountll(z);}
void evaluate(){pairs++;int t[80],sp[80],owner[80];fill(t,t+2*side,-1);fill(sp,sp+2*side,-1);U h[20]={};int entries=0;for(int s=0;s<2;s++){auto &c=s?d:g;auto &o=s?g:d;for(int j=0;j<N;j++){int v=c[j],x=(1-s)*side+2*o[v/2]+v%2,ev=j<M?j:M+s*(M/2)+(j-M)/2;t[x]=ev;h[ev]|=1ull<<(v/2);}
for(int j=M;j<N;j+=2)for(int i=0;i<2;i++){int x=s*side+2*c[j]+i,y=s*side+2*c[j+1]+(s==0?1-i:i);sp[x]=y;sp[y]=x;owner[x]=owner[y]=M+s*(M/2)+(j-M)/2;}}
// 80 ports for M=10: use visited array rather than a single mask.
bool seen[80]={};for(int x=0;x<2*side;x++)if(t[x]>=0&&!seen[x]){int ev=t[x],y=bp(x),l=0;h[ev]|=1ull<<((x%side)/4);while(t[y]<0){int z=sp[y];if(z<0)abort();h[ev]|=(1ull<<owner[y])|(1ull<<((y%side)/4))|(1ull<<((z%side)/4));y=bp(z);++l;}if(t[y]!=ev)return;h[ev]|=1ull<<((y%side)/4);seen[x]=seen[y]=true;if(ev<M&&l)entries|=1<<ev;}
if(entries!=(1<<E)-1)return;valid++;for(int k=0;k<N;k++)for(int j=0;j<N;j++)if(h[j]>>k&1)h[j]|=h[k];U a=0;int c=0;for(int j=0;j<M;j++){U z=h[j]>>M;a|=z;c+=z!=0;}covered+=c==M;full+=c==M&&__builtin_popcountll(a)==M;int gain=0;U dp[1024]={};for(int m=1;m<(1<<M);m++){int j=__builtin_ctz((unsigned)m);dp[m]=dp[m&(m-1)]|(h[j]>>M);gain=max(gain,2*(__builtin_popcount((unsigned)m)-__builtin_popcountll(dp[m])));}
if(gain<=best){if(gain<best){best=gain;cerr<<"BEST "<<M<<' '<<E<<' '<<gain<<" pairs "<<pairs<<endl;}vector<int> k=g;k.insert(k.end(),d.begin(),d.end());if(saved.size()<300&&saved.insert(k).second){cout<<M<<' '<<E<<' '<<gain<<' '<<c<<' '<<__builtin_popcountll(a);for(int v:k)cout<<' '<<v;cout<<'\n';}}
}
void pairing(unsigned mask,int pos){if(!mask){evaluate();return;}int a=__builtin_ctz(mask);mask^=1u<<a;for(unsigned r=mask;r;r&=r-1){int b=__builtin_ctz(r);d[pos]=a;d[pos+1]=b;pairing(mask^(1u<<b),pos+2);}}
// Each nonreturn j forces d[g[j]/2] = 2*(g[d[j]/2]/2)+(d[j]%2),
// with parity g[d[j]/2]%2 = g[j]%2. Propagate until fixed point.
bool propagate(vector<int>&x){bool change=true;while(change){change=false;unsigned used=0;for(int j=0;j<M;j++)if(x[j]>=0){if(used>>x[j]&1)return false;used|=1u<<x[j];}for(int j=E;j<M;j++){int a=g[j]/2;if(x[j]>=0){int b=x[j]/2,k=x[j]%2;if(g[b]%2!=g[j]%2)return false;int v=2*(g[b]/2)+k;if(x[a]>=0&&x[a]!=v)return false;if(x[a]<0){x[a]=v;change=true;}}else if(x[a]>=0){int v=x[a],b=-1;for(int q=0;q<M;q++)if(g[q]==2*(v/2)+g[j]%2)b=q;if(b<0)return false;x[j]=2*b+v%2;change=true;}}}return true;}
void dfs(vector<int>x){if(budget<=0)return;if(!propagate(x)){dead++;return;}int j=-1;for(int k=E;k<M;k++)if(x[k]<0){j=k;break;}if(j<0)for(int k=0;k<E;k++)if(x[k]<0){j=k;break;}if(j<0){budget--;assigns++;copy(x.begin(),x.end(),d.begin());int c=cover();fullcover+=c==M; // prioritize full phase coverage; retain some partial controls
if(c<M&&((assigns%64)!=0||c<M-3))return;unsigned rem=(1u<<N)-1;for(int v:x)rem^=1u<<v;pairing(rem,M);return;}
unsigned used=0;for(int v:x)if(v>=0)used|=1u<<v;vector<int> opts;for(int v=0;v<N;v++)if(!(used>>v&1))opts.push_back(v);shuffle(opts.begin(),opts.end(),rng);for(int v:opts){auto y=x;y[j]=v;dfs(y);if(budget<=0)return;}}
int main(int argc,char**argv){M=atoi(argv[1]);E=atoi(argv[2]);int num=atoi(argv[3]);N=2*M;side=4*M;g.resize(N);d.resize(N);vector<vector<int>> seeds;vector<int> tmp(N);while(cin>>tmp[0]){for(int i=1;i<N;i++)cin>>tmp[i];seeds.push_back(tmp);}for(int k=0;k<num;k++){if(k<(int)seeds.size())g=seeds[k];else if(!seeds.empty()&&k%2){g=seeds[rng()%seeds.size()];for(int r=0;r<1+(k%3);r++)swap(g[rng()%N],g[rng()%N]);}else{iota(g.begin(),g.end(),0);shuffle(g.begin(),g.end(),rng);}roots++;budget=64;dfs(vector<int>(M,-1));limited+=budget==0;if(k%1000==999)cerr<<"progress "<<k+1<<' '<<assigns<<' '<<fullcover<<' '<<pairs<<' '<<valid<<endl;if(best==0)break;}cerr<<"FINAL "<<M<<' '<<E<<' '<<roots<<' '<<dead<<' '<<assigns<<' '<<fullcover<<' '<<pairs<<' '<<valid<<' '<<covered<<' '<<full<<' '<<limited<<' '<<best<<endl;}

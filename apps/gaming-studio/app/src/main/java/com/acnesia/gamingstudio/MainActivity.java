package com.acnesia.gamingstudio;
import android.app.Activity;
import android.os.Bundle;
import android.content.Intent;
import android.webkit.*;
import android.widget.Toast;
import org.json.*;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.concurrent.Executors;
import java.util.concurrent.ExecutorService;

public class MainActivity extends Activity {
 WebView web;
 final ExecutorService worker=Executors.newSingleThreadExecutor();
 @Override public void onCreate(Bundle b){
 super.onCreate(b);getWindow().setStatusBarColor(0xff080b12);getWindow().setNavigationBarColor(0xff101522);
 web=new WebView(this);web.setBackgroundColor(0xff080b12);setContentView(web);
 WebSettings s=web.getSettings();s.setJavaScriptEnabled(true);s.setDomStorageEnabled(true);s.setAllowFileAccess(false);s.setAllowContentAccess(false);
 web.setWebChromeClient(new WebChromeClient());
 WebView.setWebContentsDebuggingEnabled((getApplicationInfo().flags & android.content.pm.ApplicationInfo.FLAG_DEBUGGABLE)!=0 && getIntent().getBooleanExtra("smoke_test",false));
 web.setWebViewClient(new WebViewClient(){
 @Override public boolean shouldOverrideUrlLoading(WebView v,WebResourceRequest r){return true;}
 });
 web.addJavascriptInterface(new Bridge(),"Studio");
 web.loadUrl("file:///android_asset/index.html");
 }
 void js(String code){runOnUiThread(()->{if(!isFinishing()&&web!=null)web.evaluateJavascript(code,null);});}
 String read(InputStream in,int max)throws IOException{try(InputStream x=in;ByteArrayOutputStream out=new ByteArrayOutputStream()){byte[] b=new byte[4096];int n;while((n=x.read(b))!=-1){if(out.size()+n>max)throw new IOException("Fichier trop grand");out.write(b,0,n);}return new String(out.toByteArray(),StandardCharsets.UTF_8);}}
 public class Bridge {
 @JavascriptInterface public String load(){return getPreferences(0).getString("games","[]");}
 @JavascriptInterface public void save(String value){try{JSONArray a=new JSONArray(value);if(a.length()>20000||value.length()>4000000)return;getPreferences(0).edit().putString("games",a.toString()).apply();}catch(JSONException ignored){}}
 @JavascriptInterface public void search(String query,int request){if(query.length()>100||query.trim().length()<2)return;worker.execute(()->{HttpURLConnection c=null;try{
 URL url=new URL("https://store.steampowered.com/api/storesearch/?term="+URLEncoder.encode(query,"UTF-8")+"&l=french&cc=fr");
 c=(HttpURLConnection)url.openConnection();c.setConnectTimeout(6000);c.setReadTimeout(6000);c.setInstanceFollowRedirects(false);
 if(c.getResponseCode()!=200)throw new IOException("HTTP "+c.getResponseCode());
 JSONArray result=new JSONObject(read(c.getInputStream(),1000000)).optJSONArray("items");JSONArray out=new JSONArray();
 if(result!=null)for(int i=0;i<Math.min(result.length(),30);i++){JSONObject item=result.optJSONObject(i);if(item==null)continue;int id=item.optInt("id");String name=item.optString("name");if(id<=0||name.isEmpty())continue;JSONObject g=new JSONObject();g.put("title",name);g.put("steam",id);g.put("platforms",new JSONArray().put("PC / Steam").put("Steam Deck"));g.put("genre","Steam");out.put(g);}
 js("window.remoteResult("+request+","+JSONObject.quote(out.toString())+",false)");
 }catch(Exception e){js("window.remoteResult("+request+",'[]',true)");}finally{if(c!=null)c.disconnect();}});}
 @JavascriptInterface public void exportData(){runOnUiThread(()->{Intent i=new Intent(Intent.ACTION_CREATE_DOCUMENT);i.setType("application/json");i.addCategory(Intent.CATEGORY_OPENABLE);i.putExtra(Intent.EXTRA_TITLE,"gaming-studio-backup.json");startActivityForResult(i,21);});}
 @JavascriptInterface public void importData(){runOnUiThread(()->{Intent i=new Intent(Intent.ACTION_OPEN_DOCUMENT);i.setType("application/json");i.addCategory(Intent.CATEGORY_OPENABLE);startActivityForResult(i,22);});}
 }
 @Override protected void onActivityResult(int request,int result,Intent data){super.onActivityResult(request,result,data);if(result!=RESULT_OK||data==null||data.getData()==null)return;try{
 if(request==21){try(OutputStream o=getContentResolver().openOutputStream(data.getData())){if(o==null)throw new IOException();o.write(getPreferences(0).getString("games","[]").getBytes(StandardCharsets.UTF_8));}Toast.makeText(this,"Sauvegarde exportée",Toast.LENGTH_SHORT).show();}
 if(request==22){String content=read(getContentResolver().openInputStream(data.getData()),4000000);new JSONArray(content);js("window.importBackup("+JSONObject.quote(content)+")");}
 }catch(Exception e){Toast.makeText(this,"Impossible de lire ou écrire la sauvegarde",Toast.LENGTH_LONG).show();}}
 @Override public void onBackPressed(){js("window.studioBack()");}
 @Override protected void onDestroy(){worker.shutdownNow();if(web!=null){web.removeJavascriptInterface("Studio");web.destroy();web=null;}super.onDestroy();}
}

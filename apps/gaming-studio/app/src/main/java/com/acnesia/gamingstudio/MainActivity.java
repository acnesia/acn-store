package com.acnesia.gamingstudio;

import android.app.*;
import android.os.Bundle;
import android.content.res.ColorStateList;
import android.graphics.Color;
import android.graphics.Typeface;
import android.graphics.drawable.GradientDrawable;
import android.text.*;
import android.view.*;
import android.widget.*;
import org.json.*;
import java.util.*;

public class MainActivity extends Activity {
 final int BG=0xff101522, CARD=0xff1c2435, BLUE=0xff397cff, WHITE=0xfff5f7ff, MUTED=0xffa6b3ca;
 final String[] platforms={"PC / Steam","PC / Epic Games","PC / Autre","PS5","PS4","PS3","PS2 / PS1","Xbox Series","Xbox One","Xbox 360","Nintendo Switch 2","Nintendo Switch","Nintendo 3DS / DS","Steam Deck","Android / iOS","Autre"};
 final String[] states={"À commencer","En cours","Terminé","Abandonné","À acheter"};
 final ArrayList<JSONObject> games=new ArrayList<>();
 LinearLayout root, list; String tab="Bibliothèque", filter="Toutes", query="";
 int dp(float n){return (int)(n*getResources().getDisplayMetrics().density+.5f);}
 @Override public void onCreate(Bundle b){super.onCreate(b);getWindow().setStatusBarColor(BG);getWindow().setNavigationBarColor(BG);try{JSONArray a=new JSONArray(getPreferences(0).getString("games","[]"));for(int i=0;i<a.length();i++)games.add(a.getJSONObject(i));}catch(JSONException e){ }show();}
 void save(){JSONArray a=new JSONArray();for(JSONObject g:games)a.put(g);getPreferences(0).edit().putString("games",a.toString()).apply();}
 GradientDrawable bg(int color,int radius){GradientDrawable d=new GradientDrawable();d.setColor(color);d.setCornerRadius(dp(radius));return d;}
 LinearLayout col(){LinearLayout l=new LinearLayout(this);l.setOrientation(LinearLayout.VERTICAL);return l;}
 LinearLayout row(){LinearLayout l=new LinearLayout(this);l.setOrientation(LinearLayout.HORIZONTAL);l.setGravity(Gravity.CENTER_VERTICAL);return l;}
 TextView text(String s,int size,int color,boolean bold){TextView v=new TextView(this);v.setText(s);v.setTextSize(size);v.setTextColor(color);if(bold)v.setTypeface(Typeface.DEFAULT,Typeface.BOLD);return v;}
 void add(LinearLayout l,View v){l.addView(v,new LinearLayout.LayoutParams(-1,-2));}
 void gap(LinearLayout l,int n){View v=new View(this);l.addView(v,new LinearLayout.LayoutParams(1,dp(n)));}
 TextView button(String s,int color,Runnable action){TextView v=text(s,14,WHITE,true);v.setGravity(Gravity.CENTER);v.setPadding(dp(12),dp(12),dp(12),dp(12));v.setBackground(bg(color,12));v.setOnClickListener(x->action.run());return v;}
 LinearLayout card(){LinearLayout l=col();l.setPadding(dp(16),dp(14),dp(16),dp(14));l.setBackground(bg(CARD,16));return l;}
 void show(){
 root=col();root.setPadding(dp(16),dp(12),dp(16),dp(12));root.setBackgroundColor(BG);setContentView(root);
 LinearLayout head=row();TextView title=text("GAMING STUDIO",22,WHITE,true);head.addView(title,new LinearLayout.LayoutParams(0,-2,1));head.addView(button("+ Jeu",BLUE,()->edit(null)));add(root,head);
 add(root,text("Ta collection, ton univers.",13,MUTED,false));gap(root,12);
 LinearLayout nav=row();for(String t:new String[]{"Bibliothèque","Envies","Stats"}){TextView b=button(t,t.equals(tab)?BLUE:CARD,()->{tab=t;query="";filter="Toutes";show();});LinearLayout.LayoutParams p=new LinearLayout.LayoutParams(0,-2,1);p.setMargins(dp(2),0,dp(2),0);nav.addView(b,p);}add(root,nav);gap(root,12);
 if(!tab.equals("Stats")){
 EditText search=new EditText(this);search.setSingleLine(true);search.setTextColor(WHITE);search.setHintTextColor(MUTED);search.setHint("Rechercher un jeu");search.setText(query);search.setTextSize(15);add(root,search);
 Spinner sp=new Spinner(this);ArrayList<String> options=new ArrayList<>();options.add("Toutes");Collections.addAll(options,platforms);ArrayAdapter<String> adapter=new ArrayAdapter<>(this,android.R.layout.simple_spinner_item,options);adapter.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);sp.setAdapter(adapter);sp.setSelection(Math.max(0,options.indexOf(filter)));add(root,sp);sp.setOnItemSelectedListener(new android.widget.AdapterView.OnItemSelectedListener(){public void onItemSelected(AdapterView<?> p,View v,int pos,long id){filter=options.get(pos);render();}public void onNothingSelected(AdapterView<?> p){}});
 search.addTextChangedListener(new TextWatcher(){public void beforeTextChanged(CharSequence s,int st,int c,int a){}public void onTextChanged(CharSequence s,int st,int before,int count){query=s.toString();render();}public void afterTextChanged(Editable e){}});
 }
 ScrollView scroll=new ScrollView(this);scroll.setFillViewport(true);list=col();scroll.addView(list);root.addView(scroll,new LinearLayout.LayoutParams(-1,0,1));render();
 }
 boolean wanted(JSONObject g){return g.optString("status").equals("À acheter");}
 String hours(double n){return String.format(Locale.FRANCE,"%.1f h",n);}
 void render(){if(list==null)return;list.removeAllViews();if(tab.equals("Stats")){stats();return;}
 int count=0;for(JSONObject g:games){if(tab.equals("Envies")!=wanted(g))continue;if(!filter.equals("Toutes")&&!filter.equals(g.optString("platform")))continue;if(!g.optString("title").toLowerCase(Locale.ROOT).contains(query.toLowerCase(Locale.ROOT)))continue;count++;
 LinearLayout c=card();add(c,text(g.optString("title"),19,WHITE,true));gap(c,4);add(c,text(g.optString("platform")+"  •  "+g.optString("status"),13,MUTED,false));
 if(!wanted(g)){gap(c,8);ProgressBar bar=new ProgressBar(this,null,android.R.attr.progressBarStyleHorizontal);bar.setMax(100);bar.setProgress(g.optInt("progress"));bar.setProgressTintList(ColorStateList.valueOf(BLUE));add(c,bar);add(c,text(g.optInt("progress")+" %  ·  "+hours(g.optDouble("hours",0)),13,MUTED,false));}else if(!g.optString("price").isEmpty()){gap(c,4);add(c,text("Budget : "+g.optString("price")+" €",14,WHITE,false));}
 gap(c,8);add(c,button("Modifier",0xff2d3a51,()->edit(g)));add(list,c);gap(list,10);}
 if(count==0){LinearLayout c=card();add(c,text("Aucun jeu pour le moment",18,WHITE,true));gap(c,6);add(c,text("Ajoute un jeu avec le bouton + Jeu ou change le filtre.",14,MUTED,false));add(list,c);}
 }
 void stats(){int owned=0,finished=0,playing=0,wish=0;double total=0;Map<String,Integer> by=new TreeMap<>();for(JSONObject g:games){if(wanted(g)){wish++;continue;}owned++;if(g.optString("status").equals("Terminé"))finished++;if(g.optString("status").equals("En cours"))playing++;total+=g.optDouble("hours",0);String p=g.optString("platform");by.put(p,by.containsKey(p)?by.get(p)+1:1);}
 stat("Jeux possédés",String.valueOf(owned));stat("Temps de jeu total",hours(total));stat("Terminés / En cours",finished+" / "+playing);stat("Liste d’envies",String.valueOf(wish));LinearLayout c=card();add(c,text("Par plateforme",18,WHITE,true));for(Map.Entry<String,Integer> e:by.entrySet()){gap(c,10);add(c,text(e.getKey()+"  •  "+e.getValue(),14,MUTED,false));}if(by.isEmpty())add(c,text("Aucune donnée",14,MUTED,false));add(list,c);}
 void stat(String label,String value){LinearLayout c=card();add(c,text(label,14,MUTED,false));add(c,text(value,30,WHITE,true));add(list,c);gap(list,10);}
 EditText field(LinearLayout l,String label,String value,int input){add(l,text(label,13,MUTED,false));EditText e=new EditText(this);e.setSingleLine(true);e.setInputType(input);e.setText(value);add(l,e);gap(l,8);return e;}
 Spinner select(LinearLayout l,String label,String[] values,String current){add(l,text(label,13,MUTED,false));Spinner s=new Spinner(this);ArrayAdapter<String> a=new ArrayAdapter<>(this,android.R.layout.simple_spinner_item,values);a.setDropDownViewResource(android.R.layout.simple_spinner_dropdown_item);s.setAdapter(a);s.setSelection(Math.max(0,Arrays.asList(values).indexOf(current)));add(l,s);gap(l,12);return s;}
 void edit(JSONObject old){
 LinearLayout form=col();form.setPadding(dp(20),dp(8),dp(20),dp(8));
 EditText name=field(form,"Nom du jeu",old==null?"":old.optString("title"),InputType.TYPE_CLASS_TEXT|InputType.TYPE_TEXT_FLAG_CAP_SENTENCES);
 Spinner platform=select(form,"Plateforme",platforms,old==null?platforms[0]:old.optString("platform"));
 Spinner status=select(form,"Statut",states,old==null?(tab.equals("Envies")?"À acheter":states[0]):old.optString("status"));
 EditText progress=field(form,"Progression (0–100 %)",old==null?"0":String.valueOf(old.optInt("progress")),InputType.TYPE_CLASS_NUMBER);
 EditText time=field(form,"Heures jouées",old==null?"0":String.valueOf(old.optDouble("hours",0)),InputType.TYPE_CLASS_NUMBER|InputType.TYPE_NUMBER_FLAG_DECIMAL);
 EditText price=field(form,"Prix souhaité (€), facultatif",old==null?"":old.optString("price"),InputType.TYPE_CLASS_NUMBER|InputType.TYPE_NUMBER_FLAG_DECIMAL);
 ScrollView scroll=new ScrollView(this);scroll.addView(form);
 AlertDialog.Builder b=new AlertDialog.Builder(this).setTitle(old==null?"Ajouter un jeu":"Modifier le jeu").setView(scroll).setPositiveButton("Enregistrer",null).setNegativeButton("Annuler",null);
 if(old!=null)b.setNeutralButton("Supprimer",(d,w)->new AlertDialog.Builder(this).setMessage("Supprimer ce jeu de ta collection ?").setNegativeButton("Annuler",null).setPositiveButton("Supprimer",(a,z)->{games.remove(old);save();render();}).show());
 AlertDialog d=b.create();d.show();d.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(v->{String n=name.getText().toString().trim();if(n.isEmpty()){name.setError("Nom obligatoire");return;}int pr;double h;try{pr=Integer.parseInt(progress.getText().toString().trim());if(pr<0||pr>100)throw new NumberFormatException();}catch(Exception e){progress.setError("Entre 0 et 100");return;}try{h=Double.parseDouble(time.getText().toString().replace(',','.'));if(!Double.isFinite(h)||h<0||h>1000000)throw new NumberFormatException();}catch(Exception e){time.setError("Heures invalides");return;}
 String st=status.getSelectedItem().toString();if(st.equals("Terminé"))pr=100;JSONObject g=new JSONObject();try{g.put("title",n);g.put("platform",platform.getSelectedItem().toString());g.put("status",st);g.put("progress",pr);g.put("hours",h);g.put("price",price.getText().toString().trim());}catch(JSONException e){return;}
 if(old==null)games.add(g);else games.set(games.indexOf(old),g);save();d.dismiss();render();});
 }
}

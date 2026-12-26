"""Exercise semantic field discovery and fail-closed cases on the host JVM."""
from _build_support import *

test = BUILD/'policy-test'
annotation = test/'com/google/gson/annotations/SerializedName.java'
annotation.parent.mkdir(parents=True, exist_ok=True)
annotation.write_text('''package com.google.gson.annotations;
import java.lang.annotation.*;
@Retention(RetentionPolicy.RUNTIME) @Target(ElementType.FIELD)
public @interface SerializedName { String value(); }
''', 'utf8')
source = test/'PolicyTest.java'
source.write_text('''package com.axuan.douyinbackgroundplay;
import com.google.gson.annotations.SerializedName;
import java.lang.reflect.Field;
public class PolicyTest {
 static class Renamed { @SerializedName("listen_video_status") private long arbitrary=1; long other=9; }
 static class IntFlag { @SerializedName("listen_video_status") int newer=1; }
 static class Missing { long C=1; }
 static class Wrong { @SerializedName("listen_video_status") String x="1"; }
 static class Ambiguous { @SerializedName("listen_video_status") int a=1; @SerializedName("listen_video_status") long b=1; }
 static void check(boolean value) { if(!value) throw new AssertionError(); }
 static void rejects(Class<?> cls) throws Exception {
  try { StatusPolicy.resolve(cls); throw new AssertionError("accepted "+cls); }
  catch(ReflectiveOperationException | IllegalStateException expected) { }
 }
 public static void main(String[] args) throws Exception {
  Renamed model=new Renamed(); Field field=StatusPolicy.resolve(Renamed.class);
  check(StatusPolicy.allow(field,model)); check(model.arbitrary==0 && model.other==9);
  check(!StatusPolicy.allow(field,model)); check(!StatusPolicy.allow(field,null));
  for(long value:new long[]{-1,0,2,3,Long.MAX_VALUE}) {model.arbitrary=value;check(!StatusPolicy.allow(field,model));check(model.arbitrary==value);}
  IntFlag i=new IntFlag();check(StatusPolicy.allow(StatusPolicy.resolve(IntFlag.class),i));check(i.newer==0);
  rejects(Missing.class);rejects(Wrong.class);rejects(Ambiguous.class);
  System.out.println("PASS: renamed field, int/long, unchanged states, null, other fields, missing/type/ambiguity");
 }
}
''','utf8')
run(java_tool('javac'), '-encoding', 'UTF-8', '-d', test, ROOT/'StatusPolicy.java', annotation, source)
run(java_tool('java'), '-cp', test, 'com.axuan.douyinbackgroundplay.PolicyTest')

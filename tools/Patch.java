import java.nio.file.*;
import org.objectweb.asm.*;
import org.objectweb.asm.tree.*;
public class Patch implements Opcodes {
  public static void main(String[] args) throws Exception {
    String id="com/sci/torcherino/blocks/tiles/TileTorcherino";
    ClassReader reader=new ClassReader(Files.readAllBytes(Paths.get("TileTorcherino.class")));
    ClassNode cls=new ClassNode();
    reader.accept(cls,0);
    int bounds=0,labels=0;
    for(MethodNode m:cls.methods) {
      for(AbstractInsnNode n:m.instructions.toArray()) {
        if(m.name.equals("updateCachedModeIfNeeded") && n.getOpcode()==PUTFIELD){
          String field=((FieldInsnNode)n).name;
          if(!field.equals("yMin")&&!field.equals("yMax"))continue;
          AbstractInsnNode op=n.getPrevious(), k=op.getPrevious();
          if(op.getOpcode()!=(field.equals("yMin")?ISUB:IADD)||k.getOpcode()!=ICONST_1)throw new AssertionError();
          m.instructions.insertBefore(k,new VarInsnNode(ALOAD,0));
          m.instructions.set(k,new FieldInsnNode(GETFIELD,id,"mode","B"));
          bounds++;
        }
        if(m.name.equals("<clinit>") && n instanceof LdcInsnNode){
          LdcInsnNode s=(LdcInsnNode)n;
          for(int w=5;w<=9;w+=2)if(("Area: "+w+"x3x"+w).equals(s.cst)){
              s.cst="Area: "+w+"x"+w+"x"+w;
              labels++;
          }
        }
      }
    }
    if(bounds!=2||labels!=3)throw new IllegalArgumentException("Unexpected Torcherino class");
    ClassWriter writer=new ClassWriter(ClassWriter.COMPUTE_MAXS);
    cls.accept(writer);
    Files.write(Paths.get("TileTorcherino.class"),writer.toByteArray());
  }
}

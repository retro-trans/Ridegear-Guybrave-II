import java.io.*;
import java.awt.image.BufferedImage;
import jpsxdec.psxvideo.encode.*;
import jpsxdec.psxvideo.bitstreams.BitStreamUncompressor_STRv2.BitStreamCompressor_STRv2;

public class Credits {
    public static void main(String[] args) throws Exception {
        DataInputStream in = new DataInputStream(new BufferedInputStream(System.in));
        DataOutputStream out = new DataOutputStream(new BufferedOutputStream(System.out));
        int[] rgb = new int[320 * 224];
        for (int limit; (limit = in.readInt()) > 0;) {
            BufferedImage image = new BufferedImage(320,224,BufferedImage.TYPE_INT_RGB);
            for(int i=0;i<rgb.length;i++) rgb[i] = in.readUnsignedByte()*0x010101;
            image.setRGB(0,0,320,224,rgb,0,320);
            MdecEncoder enc = new MdecEncoder(new PsxYCbCrImage(image),320,224);
            for(int q=2;;q++) {
                if(q>24) throw new IOException("Frame too large");
                for(MacroBlockEncoder mb:enc) mb.setToFullEncode(new int[]{q,q,q,q,q,q});
                byte[] data = new BitStreamCompressor_STRv2(280,q).compress(enc.getStream());
                if(data.length>limit) continue;
                out.writeInt(data.length);
                out.write(data);
                break;
            }
        }
        out.flush();
    }
}

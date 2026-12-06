import java.awt.BasicStroke;
import java.awt.Color;
import java.awt.GradientPaint;
import java.awt.Graphics2D;
import java.awt.RenderingHints;
import java.awt.geom.Path2D;
import java.awt.image.BufferedImage;
import java.nio.file.Files;
import java.nio.file.Path;
import javax.imageio.ImageIO;

/** Renders the store icon from simple vector shapes using only the JDK. */
public class RenderIcon {
    public static void main(String[] args) throws Exception {
        int s = 512;
        BufferedImage image = new BufferedImage(s, s, BufferedImage.TYPE_INT_ARGB);
        Graphics2D g = image.createGraphics();
        g.setRenderingHint(RenderingHints.KEY_ANTIALIASING, RenderingHints.VALUE_ANTIALIAS_ON);
        g.setRenderingHint(RenderingHints.KEY_RENDERING, RenderingHints.VALUE_RENDER_QUALITY);
        g.setPaint(new GradientPaint(35, 25, new Color(243, 250, 247), 480, 490, new Color(211, 234, 225)));
        g.fillRoundRect(0, 0, s, s, 120, 120);

        g.setColor(new Color(30, 107, 98, 36));
        g.setStroke(new BasicStroke(13, BasicStroke.CAP_ROUND, BasicStroke.JOIN_ROUND));
        g.drawArc(58, 58, 396, 396, 16, 148);
        g.drawArc(58, 58, 396, 396, 196, 148);

        g.setColor(new Color(23, 102, 93));
        g.fillRoundRect(83, 284, 346, 134, 24, 24);
        g.setColor(new Color(246, 251, 249));
        g.fillRoundRect(113, 214, 286, 70, 15, 15);
        g.fillRoundRect(135, 157, 242, 57, 14, 14);
        g.fillRoundRect(164, 109, 184, 48, 12, 12);

        g.setColor(new Color(188, 111, 67));
        Path2D tower = new Path2D.Double();
        tower.moveTo(244, 45); tower.lineTo(268, 45); tower.lineTo(282, 109); tower.lineTo(230, 109); tower.closePath();
        g.fill(tower);
        g.setColor(new Color(23, 102, 93));
        Path2D plane = new Path2D.Double();
        plane.moveTo(256, 24); plane.lineTo(274, 49); plane.lineTo(257, 45); plane.lineTo(238, 52); plane.closePath();
        g.fill(plane);

        g.setColor(new Color(172, 219, 198));
        for (int x : new int[]{118, 174, 230, 286, 342, 398}) {
            g.fillRoundRect(x, 311, 32, 30, 7, 7);
            g.fillRoundRect(x, 359, 32, 30, 7, 7);
        }
        g.setColor(new Color(244, 251, 247));
        g.setStroke(new BasicStroke(6, BasicStroke.CAP_ROUND, BasicStroke.JOIN_ROUND));
        g.drawLine(102, 449, 410, 449);
        g.drawLine(131, 470, 380, 470);
        g.dispose();

        Path out = Path.of("icons/com.acnesia.skyporttycoon.png");
        Files.createDirectories(out.getParent());
        ImageIO.write(image, "png", out.toFile());
    }
}

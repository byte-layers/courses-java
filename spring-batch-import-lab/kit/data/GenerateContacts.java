import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.text.Normalizer;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Random;

/**
 * Génère les fichiers de contacts fictifs du lab spring-batch-import-lab.
 *
 *   java GenerateContacts.java <dossier de sortie>
 *
 * Écrit contacts-2026-11.csv et contacts-2026-12.csv, 20 000 contacts chacun, toujours les mêmes
 * (graine fixe). Les noms viennent de listes courantes, les adresses mail sont sur les domaines
 * réservés example.org, example.com et example.net, les numéros dans la plage 06 39 98 réservée
 * à la fiction par l'ARCEP. Quelques lignes sont fausses exprès, à des places connues :
 *
 * contacts-2026-11.csv (numéro de ligne du fichier, en-tête = ligne 1)
 *   2346   six colonnes au lieu de sept          erreur de lecture
 *   5679   adresse mail sans @                   erreur de validation
 *   8081   nom vide                              erreur de validation
 *   11112  adresse mail qui finit par @          erreur de validation
 *   13580  huit colonnes au lieu de sept         erreur de lecture
 *   16001  adresse mail avec une espace          erreur de validation
 *   19192  nom fait d'espaces                    erreur de validation
 *
 * contacts-2026-12.csv
 *   12346  code postal à six chiffres (310000), trop long pour la colonne zip_code VARCHAR(5)
 */
public class GenerateContacts {

    static final int COUNT = 20_000;

    static final String[] LASTNAMES = {"Martin", "Bernard", "Thomas", "Petit", "Robert", "Richard",
        "Durand", "Dubois", "Moreau", "Laurent", "Simon", "Michel", "Lefèvre", "Leroy", "Roux",
        "David", "Bertrand", "Morel", "Fournier", "Girard", "Bonnet", "Dupont", "Lambert", "Fontaine",
        "Rousseau", "Vincent", "Muller", "Faure", "André", "Mercier", "Blanc", "Guérin", "Boyer",
        "Garnier", "Chevalier", "François", "Legrand", "Gauthier", "Garcia", "Perrin", "Robin",
        "Clément", "Morin", "Nicolas", "Henry", "Roussel", "Mathieu", "Gautier", "Masson", "Marchand"};

    static final String[] FIRSTNAMES = {"Léa", "Karim", "Sophie", "Lucas", "Emma", "Hugo", "Chloé",
        "Louis", "Camille", "Nathan", "Manon", "Jules", "Inès", "Gabriel", "Sarah", "Arthur", "Julie",
        "Adam", "Nathalie", "Julien", "Hélène", "Thomas", "Clara", "Mehdi", "Alice", "Paul", "Zoé",
        "Yanis", "Laura", "Antoine", "Pauline", "Maxime", "Anaïs", "Romain", "Élodie", "Nicolas",
        "Sandrine", "Olivier", "Céline", "Pierre", "Amina", "Théo", "Margaux", "Victor", "Lina",
        "Bruno", "Isabelle", "Malik", "Agnès", "Jérôme"};

    static final String[][] CITIES = {{"Toulouse", "31000"}, {"Paris", "75011"}, {"Lyon", "69003"},
        {"Marseille", "13006"}, {"Nantes", "44000"}, {"Bordeaux", "33000"}, {"Lille", "59000"},
        {"Rennes", "35000"}, {"Strasbourg", "67000"}, {"Montpellier", "34000"}, {"Nice", "06000"},
        {"Grenoble", "38000"}, {"Dijon", "21000"}, {"Angers", "49000"}, {"Brest", "29200"},
        {"Saint-Étienne", "42000"}, {"Le Mans", "72000"}, {"Reims", "51100"}, {"Tours", "37000"},
        {"Clermont-Ferrand", "63000"}, {"Limoges", "87000"}, {"Albi", "81000"}, {"Pau", "64000"},
        {"Annecy", "74000"}, {"Rouen", "76000"}, {"Metz", "57000"}, {"Nancy", "54000"},
        {"Poitiers", "86000"}, {"Caen", "14000"}, {"Perpignan", "66000"}};

    static final String[] GROUPS = {"Famille", "Amis", "Travail", "Clients"};
    static final String[] DOMAINS = {"example.org", "example.com", "example.net"};
    static final String HEADER = "nom;prenom;email;telephone;ville;code_postal;groupe";

    public static void main(String[] args) throws IOException {
        Path out = Path.of(args.length > 0 ? args[0] : ".");
        Files.createDirectories(out);
        write(out.resolve("contacts-2026-11.csv"), 1, new Random(202611), Map.of(
            2345, "short", 5678, "no-at", 8080, "no-lastname", 11111, "at-end",
            13579, "long", 16000, "space", 19191, "blank-lastname"));
        write(out.resolve("contacts-2026-12.csv"), COUNT + 1, new Random(202612), Map.of(
            12345, "zip-too-long"));
    }

    static void write(Path file, int firstId, Random random, Map<Integer, String> defects) throws IOException {
        List<String> lines = new ArrayList<>(COUNT + 1);
        lines.add(HEADER);
        for (int i = 1; i <= COUNT; i++) {
            int id = firstId + i - 1;
            String lastname = pick(random, LASTNAMES);
            String firstname = pick(random, FIRSTNAMES);
            String[] city = CITIES[random.nextInt(CITIES.length)];
            String email = ascii(firstname) + "." + ascii(lastname) + "." + id + "@" + pick(random, DOMAINS);
            String phone = phone(random);
            String group = pick(random, GROUPS);
            String zip = city[1];
            // Des saisies irrégulières, que le traitement doit normaliser.
            int style = random.nextInt(10);
            if (style == 0) lastname = lastname.toUpperCase();
            else if (style == 1) lastname = lastname.toLowerCase();
            else if (style == 2) lastname = "  " + lastname + " ";
            if (random.nextInt(8) == 0) email = email.toUpperCase();
            else if (random.nextInt(12) == 0) email = " " + email;
            String defect = defects.get(i);
            if (defect != null) {
                switch (defect) {
                    case "no-at" -> email = email.replace("@", "");
                    case "no-lastname" -> lastname = "";
                    case "at-end" -> email = email.substring(0, email.indexOf('@') + 1);
                    case "space" -> email = email.replace(".", " ").replaceFirst(" ([a-z]+)$", ".$1");
                    case "blank-lastname" -> lastname = "   ";
                    case "zip-too-long" -> { city = new String[] {"Toulouse", "31000"}; zip = "310000"; }
                    default -> { }
                }
            }
            String line = String.join(";", lastname, firstname, email, phone, city[0], zip, group);
            if ("short".equals(defect)) line = String.join(";", lastname, firstname, email, phone, city[0], zip);
            if ("long".equals(defect)) line = line + ";VIP";
            lines.add(line);
        }
        Files.write(file, lines, StandardCharsets.UTF_8);
        System.out.println(file + " : " + COUNT + " contacts");
    }

    static String pick(Random random, String[] values) {
        return values[random.nextInt(values.length)];
    }

    static String ascii(String s) {
        return Normalizer.normalize(s, Normalizer.Form.NFD).replaceAll("\\p{M}", "").toLowerCase();
    }

    static String phone(Random random) {
        int a = random.nextInt(100), b = random.nextInt(100);
        return switch (random.nextInt(6)) {
            case 0 -> String.format("06 39 98 %02d %02d", a, b);
            case 1 -> String.format("06.39.98.%02d.%02d", a, b);
            case 2 -> String.format("+33 6 39 98 %02d %02d", a, b);
            case 3 -> "";
            default -> String.format("06399%d%02d%02d", 8, a, b);
        };
    }
}

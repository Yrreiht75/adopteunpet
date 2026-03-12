package com.adopteunpet.animals;

import com.adopteunpet.images.Image;
import jakarta.persistence.*;

@Entity
@Table(name = "animals")
public class Animal {

    @Id
    @Column(name = "external_id")
    private Long externalId;

    private String name;
    private String species;
    private String race;

    @Column(columnDefinition = "text")
    private String description;

    @OneToMany(mappedBy = "animal", cascade = CascadeType.ALL, orphanRemoval = true)
    private List<Image> images = new ArrayList<>();

    public void addImage(Image img) {
        images.add(img);
        img.setAnimal(this);
    }

    // getters/setters
}


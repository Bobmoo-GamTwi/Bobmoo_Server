package com.bobmoo.api.domain;

import jakarta.persistence.*;
import lombok.AllArgsConstructor;
import lombok.Builder;
import lombok.Getter;
import lombok.NoArgsConstructor;

import java.time.LocalDate;


@Entity
@Getter
@NoArgsConstructor
// 크롤러의 upsert 키와 같아야 한다. 기존 DB에는 backend/db/001_meal_unique.sql 적용
@Table(uniqueConstraints = @UniqueConstraint(name = "uk_meal_slot",
        columnNames = {"date", "school", "cafeteria_name", "meal_time", "course"}))
public class Meal {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    @Column(nullable = false)
    private LocalDate date;

    @Column(nullable = false)
    private String school;


    @Column(nullable = false)
    private String cafeteriaName;

    @Enumerated(EnumType.STRING)
    @Column(nullable = false) // NULL이면 UNIQUE 키가 중복을 못 막고, 응답 변환에서 NPE
    private MealTime mealTime;

    @Column(nullable = false)
    private String course;

    @Column(nullable = false, columnDefinition = "TEXT")
    private String mainMenu;

    private int price;
}

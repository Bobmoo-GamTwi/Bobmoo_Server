package com.bobmoo.api.service;

import com.bobmoo.api.domain.Meal;
import com.bobmoo.api.domain.MealTime;
import com.bobmoo.api.repository.CafeteriaRepository;
import com.bobmoo.api.repository.MealRepository;
import org.junit.jupiter.api.Test;

import java.time.LocalDate;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.when;

class MealServiceTest {

    @Test
    void missingCafeteriaRowGivesEmptyHoursInsteadOfError() {
        MealRepository meals = mock(MealRepository.class);
        Meal meal = mock(Meal.class);
        LocalDate date = LocalDate.of(2026, 9, 14);
        when(meal.getCafeteriaName()).thenReturn("생활관식당");
        when(meal.getMealTime()).thenReturn(MealTime.LUNCH);
        when(meals.findByDateAndSchoolOrderById(date, "인하대학교")).thenReturn(List.of(meal));

        var response = new MealService(meals, mock(CafeteriaRepository.class)).findMealsByDate(date, "인하대학교");

        var cafeteria = response.getSchools().getCafeterias().get(0);
        assertEquals("", cafeteria.getHours().getLunch());
        assertEquals(1, cafeteria.getMeals().get("lunch").size());
    }
}
